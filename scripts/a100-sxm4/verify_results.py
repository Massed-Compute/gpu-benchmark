"""Replay public A100 evidence and check rendered figures. Python 3.9+, offline."""
import csv
from datetime import datetime
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKU = "gpu_8x_A100_SXM4"
RAW = ROOT / "results/raw/a100-sxm4" / SKU
DOCS = ROOT / "a100-sxm4"


def require(ok, label):
    if not ok:
        raise ValueError(f"Verification failed: {label}")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def contains(page, *values):
    for v in values:
        require(v in page, f"missing published figure {v!r}")


def stamp(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def rental(folder, page, rate, start, end):
    bill = read(folder / "rental-estimate.json")
    on, off = stamp(bill["created_utc"]), stamp(bill["termination_observed_by_utc"])
    require(bill["sku"] == SKU and bill["currency"] == "USD" and
            bill["hourly_list_rate"] == rate, f"{folder.name} price")
    require(on <= start < end <= off and off-on == bill["estimated_upper_elapsed_seconds"],
            f"{folder.name} rental interval")
    require((folder / "DONE").is_file(), f"{folder.name} completion marker")
    total = rate * (off-on) / 3600
    contains(page, f"${rate:.2f}/hour", f"${total:.2f}", f"{int(off-on)//60} min {int(off-on)%60} s")
    return total


def peaks(path, offset):
    used, active = {}, set()
    with path.open() as f:
        for row in csv.reader(f, skipinitialspace=True):
            idx, name, mem, size, util = row[offset:offset+5]
            require("A100-SXM4-80GB" in name and 0 <= int(mem) <= int(size) and
                    0 <= int(util) <= 100, path.name)
            used[idx] = max(used.get(idx, 0), int(mem)/1024)
            if int(util):
                active.add(idx)
    require(set(used) == active == set(map(str, range(8))), f"eight active GPUs in {path.name}")
    return [used[str(i)] for i in range(8)]


def verify():
    q, l, fp = RAW/"qwen235b-bf16", RAW/"lora70b-bf16", RAW/"qwen235b-fp8-initialization"
    report = (DOCS/"a100-sxm4.md").read_text()
    training = (DOCS/"lora-70b.md").read_text()
    run, failure = read(q/"run.json"), read(fp/"run.json")
    rate = run["price_usd_hour"]
    require(rate > 0 and failure["price_usd_hour"] == rate and not failure["fallback"]
            and "FP8 MoE backend TRITON does not support" in (fp/"worker-errors.txt").read_text()
            and not (fp/"DONE").exists() and not list(fp.glob("vllm-c*.json"))
            and "results" not in failure, "FP8 must be a failed initialization")
    print("FP8: initialization failed as documented. No performance results.")
    require(run["fallback"] and "bfloat16" in run["serve"] and len(run["results"]) == 3, "BF16 profile")
    contains(report, run["revision"])
    for c, result in zip((1, 8, 32), run["results"]):
        row = read(q/f"vllm-c{c}.json")
        n = 5*c
        require(row["model_id"] == run["model"] and row["max_concurrency"] == result["concurrency"] == c
                and row["num_prompts"] == row["completed"] == n and row["failed"] == 0
                and row["total_input_tokens"] == row["total_output_tokens"] == n*128, f"c{c} workload")
        speed = n*128 / row["duration"]
        cost = rate * 1e6 / (3600 * speed)
        med, p99 = row["median_ttft_ms"], row["p99_ttft_ms"]
        gpu = peaks(q/f"nvidia-smi-c{c}.txt", 0)
        require(speed > 0 and math.isclose(speed, row["output_throughput"])
                and math.isclose(speed, result["output_tokens_per_second"])
                and math.isclose(cost, result["usd_per_million_output_tokens"])
                and 0 < med <= p99 and med == result["median_ttft_ms"] and p99 == result["p99_ttft_ms"]
                and gpu == [result["sampled_peak_gib"][str(i)] for i in range(8)], f"c{c} metrics")
        contains(report, f"| {c} | {n}/{n} | {speed:.2f} | {med:,.2f} ms | {p99:,.2f} ms | ${cost:.2f} |")
        print(f"BF16 c{c}: {speed:.2f} output tokens/s, ${cost:.2f}/million")
    start, end = stamp(run["started_utc"]), stamp(run["finished_utc"])
    ready = round(stamp(run["ready_utc"]) - start)
    contains(report, f"{ready//60} min {ready%60} s", f"{max(gpu):.2f} GiB")
    total = rental(q, report, rate, start, end)
    print(f"BF16 estimated rental: ${total:.2f}")

    raw, summary = read(l/"training.json"), read(l/"capture.json")
    start, end = (float((l/f"{k}.epoch").read_text()) for k in ("start", "end"))
    total = rental(l, training, rate, start, end)
    require(raw["samples"] == len(raw["source_rows"]) == len(set(raw["source_rows"])) == 512
            and raw["world_size"] == 8 and raw["warmup_steps"] == 4 and len(raw["steps"]) == 64
            and all(s["step"] == i and math.isfinite(s["mean_loss"]) for i,s in enumerate(raw["steps"],1)),
            "LoRA workload")
    seconds, steady = raw["training_seconds"], raw["steady_seconds"]
    gpu = peaks(l/"nvidia-smi.txt", 1)
    require(0 < steady < seconds <= end-start and summary["training_seconds"] == seconds
            and math.isclose(summary["cold_job_seconds"], end-start) and summary["peak_vram_sampled_GiB"] == gpu
            and math.isclose(summary["samples_s"], 512/seconds)
            and math.isclose(summary["steady_samples_s"], 480/steady), "LoRA metrics")
    contains(training, f"{seconds:.2f} seconds", f"${seconds*rate/3600:.2f}", f"{512/seconds:.3f} examples/s",
             f"{480/steady:.3f} examples/s", f"{end-start:.2f} s", f"{max(gpu):.2f} GiB",
             "| Peak | " + " | ".join(f"{p:.2f}" for p in gpu) + " |")
    contains(report, f"{seconds:.2f} seconds", f"${total:.2f}")
    print(f"LoRA: {seconds:.2f} seconds, {512/seconds:.3f} examples/s, ${total:.2f} estimated rental")


if __name__ == "__main__":
    verify()
