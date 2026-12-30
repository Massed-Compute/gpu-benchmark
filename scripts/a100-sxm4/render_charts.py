"""Rebuild the two report figures with Python 3 and Pillow >= 9.2."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "results/raw/a100-sxm4/gpu_8x_A100_SXM4"
OUT = ROOT / "a100-sxm4/images"
WHITE, DIM, LINE = "#F5F7FD", "#B4C2D7", "#2A3951"
ORANGE, AQUA = "#FF9354", "#67E1CF"


def read(folder, name):
    return json.loads((RAW / folder / (name + ".json")).read_text())


def font(size, bold):
    for name in ("Arial Bold.ttf" if bold else "Arial.ttf",
                 "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise OSError("Install Arial or DejaVu Sans")


class Figure:
    def __init__(self, tag, title):
        self.im = Image.new("RGB", (1600, 870), "#0C1627")
        self.d = ImageDraw.Draw(self.im)
        self.text(72, 63, "MASSED COMPUTE    /    " + tag, 25, ORANGE, True)
        self.text(1528, 63, "8 × A100 SXM4     /     30 DEC 2026", 24, DIM, True, True)
        self.line(107)
        self.text(72, 177, title, 54, WHITE, True)

    def line(self, y):
        self.d.line((72, y, 1528, y), LINE, 2)

    def text(self, x, y, s, size, color=WHITE, bold=False, right=False):
        f = font(size, bold)
        w = self.d.textlength(s, f)
        if not (w <= x - 48 if right else x + w <= 1552):
            raise ValueError(s)
        self.d.text((x, y), s, fill=color, font=f, anchor="rm" if right else "lm")

    def save(self, name, note):
        self.line(758)
        self.text(72, 807, note, 27, DIM)
        mark = Image.open(ROOT / "shared-images/mark-watermark-white.png").convert("RGBA")
        mark = mark.crop(mark.getbbox())
        h = round(self.im.height * .46)
        mark = mark.resize((round(mark.width * h / mark.height), h), Image.Resampling.LANCZOS)
        alpha = mark.getchannel("A").point(lambda a: int(a * .05))
        self.im.paste("white", (1568-mark.width, 838-h, 1568, 838), alpha)
        OUT.mkdir(exist_ok=True)
        self.im.save(OUT / name, optimize=True)


def inference():
    folder = "qwen235b-bf16"
    rate = read(folder, "run")["price_usd_hour"]
    rows = [read(folder, f"vllm-c{c}") for c in (1, 8, 32)]
    peak = max(r["output_throughput"] for r in rows)
    chart = Figure("QWEN3-235B  ·  BF16", "More concurrent requests lowered the cost per token")
    chart.text(72, 253, "128 input + 128 output tokens per request   /   Prefix caching on   /   One timed pass per setting", 30, DIM)
    for x, title in [(72, "Concurrent"), (325, "Output tokens/s"), (1212, "Median first token"), (1528, "USD / 1M output")]:
        chart.text(x, 356, title, 26, DIM, True, x > 1000)
    for i, row in enumerate(rows):
        y = 435 + i * 116
        chart.line(y - 54)
        speed = row["output_throughput"]
        chart.text(72, y, str(row["max_concurrency"]), 42, WHITE, True)
        end = 325 + round(455 * speed / peak)
        chart.d.rounded_rectangle((325, y-18, end, y+18), 5, AQUA)
        chart.text(end+18, y, f"{speed:.2f}", 34, WHITE, True)
        chart.text(1212, y, f"{row['median_ttft_ms']:.2f} ms", 34, WHITE, False, True)
        chart.text(1528, y, f"${rate * 1e6 / 3600 / speed:.2f}", 44, ORANGE, True, True)
    chart.save("qwen-cost.png", f"At ${rate:.2f}/hour for all eight GPUs. Steady-load cost excludes startup and idle time.")


def training():
    folder = "lora70b-bf16"
    rec, timing = read(folder, "rental-estimate"), read(folder, "capture")
    total = rec["estimated_upper_elapsed_seconds"]
    sec = timing["training_seconds"]
    rate = rec["hourly_list_rate"] / 3600
    chart = Figure("DEEPSEEK 70B  ·  LoRA", f"The full rental cost about ${total*rate:.2f}")
    chart.text(72, 253, f"{timing['samples']} GSM8K examples   /   {total//60} min {total%60} s from creation to observed shutdown", 30, DIM)
    split = 72 + round(1456 * sec / total)
    chart.d.rectangle((72, 337, split-3, 410), AQUA)
    chart.d.rectangle((split+3, 337, 1528, 410), ORANGE)
    for x, value, color in [(95, sec, AQUA), (split+26, total-sec, ORANGE)]:
        chart.text(x, 374, f"{value/total:.1%}", 32, "#0C1627", True)
    for i, (title, value, color) in enumerate([("Training loop", sec, AQUA), ("Time outside training", total-sec, ORANGE)]):
        y = 513 + 94*i
        chart.d.ellipse((72, y-11, 94, y+11), color)
        chart.text(118, y, title, 36, WHITE, True)
        chart.text(1190, y, f"{value:,.2f} seconds", 34, WHITE, False, True)
        chart.text(1528, y, f"${value*rate:.2f}", 44, color, True, True)
    chart.text(72, 702, "Time outside training includes provisioning, downloads, retries, export and verification.", 28, DIM)
    chart.save("lora-cost.png", f"Estimated from the whole-node list rate of ${rate*3600:.2f}/hour. Actual billing can differ.")


if __name__ == "__main__":
    inference()
    training()
