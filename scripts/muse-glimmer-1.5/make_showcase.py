#!/usr/bin/env python3
"""Render one showcase PNG from the raw `vllm bench serve` JSON files.

usage: make_showcase.py <raw_dir> <title> <out.png>

Every number drawn is a field of the raw JSON; nothing is estimated or derived.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BG, FG, DIM, ACCENT = (48, 10, 28), (235, 235, 235), (180, 180, 190), (120, 220, 160)
raw, title, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
assert (raw / "DONE").exists(), f"{raw} has no DONE marker"
runs = [json.loads((raw / f"vllm-c{c}.json").read_text()) for c in (1, 8, 16, 32, 64)]


def table(head, rows):
    w = [max(len(r[i]) for r in [head, *rows]) for i in range(len(head))]
    bar = lambda l, m, r: l + m.join("─" * (x + 2) for x in w) + r
    row = lambda r: "│" + "│".join(f" {c.rjust(x)} " for c, x in zip(r, w)) + "│"
    return [bar("┌", "┬", "┐"), row(head), bar("├", "┼", "┤"), *map(row, rows), bar("└", "┴", "┘")]


def f(r, k):
    return f"{r[k]:,.2f}"


lines = ["Throughput"]
lines += table(
    ["Concurrency", "Requests OK", "Failed", "Output tok/s", "Total tok/s", "Requests/s"],
    [[str(r["max_concurrency"]), str(r["completed"]), str(r["failed"]), f(r, "output_throughput"),
      f(r, "total_token_throughput"), f(r, "request_throughput")] for r in runs])
lines += ["", "Latency (ms)"]
lines += table(
    ["Concurrency", "TTFT median", "TTFT mean", "TTFT p99", "TPOT median", "TPOT mean", "TPOT p99"],
    [[str(r["max_concurrency"]), *(f(r, f"{s}_{m}_ms") for m in ("ttft", "tpot") for s in ("median", "mean", "p99"))]
     for r in runs])

try:
    big, small = (ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", s) for s in (24, 22))
except OSError:  # not macOS: any monospace font works
    big, small = ImageFont.load_default(24), ImageFont.load_default(22)
LH, PAD = 32, 44
W = int(max(big.getlength(title), *(small.getlength(x) for x in lines))) + 2 * PAD
img = Image.new("RGB", (W, 2 * PAD + 48 + LH * len(lines)), BG)
d = ImageDraw.Draw(img)
d.text((PAD, PAD), title, fill=ACCENT, font=big)
for i, line in enumerate(lines):
    color = ACCENT if line.startswith(("Through", "Latency")) else DIM if line[:1] in "┌├└" else FG
    d.text((PAD, PAD + 48 + LH * i), line, fill=color, font=small)
out.parent.mkdir(parents=True, exist_ok=True)
img.save(out)
