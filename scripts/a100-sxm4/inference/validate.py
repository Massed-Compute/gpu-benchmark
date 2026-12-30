"""Validate the PR 46 workload before computing sustained costs."""
import csv
import json
import math
from pathlib import Path

MODEL = "Qwen/Qwen3-235B-A22B-FP8"
IMAGE = "vllm/vllm-openai@sha256:0a51ea5b4ae2dc5d81890e5173f54203d2a3ae0cfffe51b8fd2afd4391bfd967"
SCHEDULE = (1, 8, 32)
BASELINE = "141e7693841411fe3f0213fd03b96849652f7095"


def verify(row, concurrency, rate, model=MODEL):
    count = 5 * concurrency
    expected = dict(backend="openai", model_id=model, num_prompts=count,
                    max_concurrency=concurrency, completed=count, failed=0,
                    total_input_tokens=128 * count, total_output_tokens=128 * count,
                    request_rate="inf")
    for key, wanted in expected.items():
        if row.get(key) != wanted:
            raise ValueError(f"c{concurrency}: {key} expected {wanted}, got {row.get(key)}")
    for key in ("duration", "output_throughput", "median_ttft_ms", "p99_ttft_ms"):
        if not math.isfinite(row[key]) or row[key] <= 0:
            raise ValueError(key)
    if not math.isfinite(rate) or rate <= 0:
        raise ValueError("invalid price")
    speed = row["output_throughput"]
    if not math.isclose(speed, count * 128 / row["duration"], rel_tol=1e-5):
        raise ValueError("sustained throughput inconsistent with clock")
    return dict(concurrency=concurrency, output_tokens_per_second=speed,
                median_ttft_ms=row["median_ttft_ms"], p99_ttft_ms=row["p99_ttft_ms"],
                usd_per_million_output_tokens=rate * 1_000_000 / (3600 * speed))


def check_node(lines, topology):
    """Require all eight physical 80 GB SXM4 GPUs before pulling any model."""
    ids = set()
    for gpu, name, _used, total, _util in csv.reader(lines, skipinitialspace=True):
        idx = int(gpu)
        if idx in ids or "A100-SXM4" not in name or int(total) < 78000:
            raise ValueError("expected eight distinct 80 GB A100 SXM4 GPUs")
        ids.add(idx)
    if ids != set(range(8)):
        raise ValueError("need exactly eight GPUs")
    nvlinked = set()
    for line in topology.splitlines():
        fields = line.split()
        if (len(fields) >= 9 and fields[0] in {f"GPU{i}" for i in ids}
                and fields[1 + int(fields[0][3:])] == "X"
                and any(f.startswith("NV") and f[2:].isdigit() for f in fields[1:9])):
            nvlinked.add(int(fields[0][3:]))
    if nvlinked != ids:
        raise ValueError("could not verify NVLink for all eight GPUs in nvidia-smi topo -m")


def gpu_samples(lines):
    peaks = {}
    busy = set()
    for gpu, name, used, total, util in csv.reader(lines, skipinitialspace=True):
        index = int(gpu)
        if "A100-SXM4" not in name or not (0 <= int(used) <= int(total)):
            raise ValueError("expected A100 SXM4 memory samples")
        peaks[index] = max(peaks.get(index, 0), int(used) / 1024)
        if int(util) > 0:
            busy.add(index)
    if set(peaks) != set(range(8)) or len(busy) != 8:
        raise ValueError("missing active samples for all eight A100s")
    return peaks


def summarize(folder, model, price):
    rows = []
    for c in SCHEDULE:
        row = verify(json.loads((folder / f"vllm-c{c}.json").read_text()), c, price, model)
        with (folder / f"nvidia-smi-c{c}.txt").open() as f:
            row["sampled_peak_gib"] = gpu_samples(f)
        rows.append(row)
    return rows
