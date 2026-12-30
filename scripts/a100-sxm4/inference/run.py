#!/usr/bin/env python3
"""Run inside one authorized disposable 8-GPU VM. Does not manage VM lifecycle."""
import argparse
import datetime
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import time
import uuid
from validate import BASELINE, MODEL, IMAGE, SCHEDULE, summarize, check_node

FALLBACK = "Qwen/Qwen3-235B-A22B"
REVISIONS = {MODEL: "39eb2b067ea6b8e3e1dd97d3cd0c7ffeaf3e1a35",
             FALLBACK: "8efa61729e24bd65b1d152b5ab5409052aa80e65"}
DOCKER = ["sudo", "-n", "docker"] if os.geteuid() else ["docker"]
SMI = ["nvidia-smi", "--query-gpu=index,name,memory.used,memory.total,utilization.gpu",
       "--format=csv,noheader,nounits"]


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def serve(model, revision):
    fp8 = model == MODEL
    return ["--model", model, "--revision", revision, "--tokenizer-revision", revision,
            "--tensor-parallel-size", "4" if fp8 else "8",
            "--pipeline-parallel-size", "2" if fp8 else "1",
            "--max-model-len", "8192", "--gpu-memory-utilization", "0.92",
            "--max-num-batched-tokens", "16384", "--trust-remote-code",
            *(["--kv-cache-dtype", "fp8", "--moe-backend", "triton"] if fp8
              else ["--dtype", "bfloat16", "--kv-cache-dtype", "auto"])]


def bench(model, revision, c):
    snapshot = "/root/.cache/huggingface/hub/models--" + model.replace("/", "--") + "/snapshots/" + revision
    return ["vllm", "bench", "serve", "--base-url", "http://localhost:8000",
            "--backend", "openai", "--endpoint", "/v1/completions", "--model", model,
            "--tokenizer", snapshot, "--dataset-name", "random", "--random-input-len", "128",
            "--random-output-len", "128", "--num-prompts", str(5*c), "--max-concurrency", str(c),
            "--request-rate", "inf", "--save-result", "--result-dir", "/tmp",
            "--result-filename", f"vllm-c{c}.json"]


def run(args):
    model = FALLBACK if args.fallback else MODEL
    if not math.isfinite(args.rate) or args.rate <= 0 or args.minutes < 1:
        raise ValueError("require positive hourly price and time limit")
    revision = args.revision or REVISIONS[model]
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("expected immutable Hugging Face commit")
    started = time.monotonic()
    name = "mc-qwen-" + uuid.uuid4().hex[:12]
    folder = args.out.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    manifest = dict(started_utc=now(), model=model, revision=revision, image=IMAGE, price_usd_hour=args.rate,
                    baseline=BASELINE, serve=serve(model, revision), fallback=args.fallback,
                    bench=[bench(model, revision, c) for c in SCHEDULE],
                    environment={"VLLM_USE_DEEP_GEMM":"0","VLLM_MOE_USE_DEEP_GEMM":"0"})
    def save():
        (folder / "run.json").write_text(json.dumps(manifest, indent=2)+"\n")
    save()

    def remaining():
        seconds = started + args.minutes * 60 - time.monotonic()
        if seconds <= 0:
            raise TimeoutError("benchmark time limit reached")
        return seconds

    def execute(cmd, capture=False):
        return sp.run(cmd, text=True, stdout=sp.PIPE if capture else None,
                      check=True, timeout=remaining()).stdout

    def record(file, cmd):
        value = execute(cmd, True)
        (folder / file).write_text(value)
        return value

    idle = record("nvidia-smi-idle.txt", SMI)
    topology = record("topology.txt", ["nvidia-smi", "topo", "-m"])
    check_node(idle.splitlines(), topology)
    record("docker-version.txt", DOCKER + ["version", "--format", "{{.Server.Version}}"])
    record("driver.txt", ["nvidia-smi", "--query-gpu=driver_version", "--format=csv"])
    execute(DOCKER + ["pull", IMAGE])
    record("image-digest.txt", DOCKER + ["image", "inspect", IMAGE, "--format", "{{json .RepoDigests}}"])
    # Fail before downloading weights if Docker lacks the NVIDIA runtime or a
    # compatible host driver, or if the image cannot see the eight devices.
    probe = ("import torch,vllm,json; "
             "assert vllm.__version__ == '0.27.1', vllm.__version__; "
             "assert torch.cuda.device_count()==8, torch.cuda.device_count(); "
             "xs=[torch.ones(1,device=f'cuda:{i}') for i in range(8)]; "
             "assert all(x.item()==1 for x in xs); "
             "print(json.dumps(dict(torch=torch.__version__, cuda=torch.version.cuda, "
             "vllm=vllm.__version__, devices=[torch.cuda.get_device_name(i) for i in range(8)])))")
    record("runtime.txt", DOCKER + ["run", "--rm", "--gpus", "all", "--entrypoint",
                                    "python3", IMAGE, "-c", probe])
    cache = Path.home()/".cache"/"hf-mc-qwen"
    cache.mkdir(parents=True, exist_ok=True)
    env = [v for k,x in manifest["environment"].items() for v in ("-e", f"{k}={x}")]
    d = DOCKER + ["exec", name]
    try:
        execute(DOCKER + ["run", "-d", "--name", name, "--gpus", "all", "--ipc=host",
                          "-v", f"{cache}:/root/.cache/huggingface", *env, IMAGE, *manifest["serve"]])
        ping = ("import urllib.request,json; "
                "print(json.load(urllib.request.urlopen('http://localhost:8000/v1/models',timeout=4))['data'][0]['id'])")
        while True:
            if execute(DOCKER+["inspect","-f","{{.State.Running}}",name],True).strip() != "true":
                raise RuntimeError("server exited, review private log")
            if sp.run(d+["python3","-c",ping], stdout=sp.PIPE, stderr=sp.DEVNULL, text=True,
                      timeout=remaining()).stdout.strip() == model:
                break
            time.sleep(min(10, remaining()))
        manifest["ready_utc"] = now()
        save()
        version = record("vllm-version.txt", d+["python3","-c","import vllm; print(vllm.__version__)"])
        if version.strip() != "0.27.1":
            raise RuntimeError("vLLM version mismatch")
        for c, cmd in zip(SCHEDULE,manifest["bench"]):
            with (folder / f"nvidia-smi-c{c}.txt").open("w") as log:
                monitor = sp.Popen(["stdbuf","-oL"]+SMI+["-lms","500"], stdout=log)
                try:
                    execute(d+cmd)
                finally:
                    monitor.terminate()
                    monitor.wait(timeout=10)
            filename=f"vllm-c{c}.json"
            execute(DOCKER+["cp",f"{name}:/tmp/{filename}",str(folder / filename)])
        shutil.copyfile(folder / "nvidia-smi-c32.txt", folder / "nvidia-smi.txt")
        manifest["results"] = summarize(folder,model,args.rate)
    finally:
        with (folder.parent / (name+".private.log")).open("w") as log:
            try:
                sp.run(DOCKER+["logs",name], stdout=log, stderr=sp.STDOUT, timeout=15)
            finally:
                sp.run(DOCKER+["rm","-f",name], timeout=30,check=True)
    manifest["finished_utc"] = now()
    manifest["runner_elapsed_s"] = time.monotonic()-started
    save()
    (folder/"DONE").write_text("DONE\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="fresh capture directory")
    parser.add_argument("--minutes",type=int,required=True,help="runner limit, reserve VM copy and shutdown time")
    parser.add_argument("--rate",type=float,required=True,help="confirmed USD/hour for the entire eight GPU VM")
    parser.add_argument("--revision",help="Override pinned HF commit to replay a specific capture.")
    parser.add_argument("--fallback",action="store_true",help="separate Qwen3-235B-A22B BF16 workload, no direct comparison")
    run(parser.parse_args())
