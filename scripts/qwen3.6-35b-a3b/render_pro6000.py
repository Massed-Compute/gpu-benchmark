#!/usr/bin/env python3
"""Render the repeated PRO 6000 Qwen3.6-35B-A3B NVFP4 measurements; never edit captured results."""
import json
from datetime import date
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
summary = json.loads((ROOT / 'qwen3.6-35b-a3b/pro-6000-nvfp4-summary.json').read_text())
rows = summary['primary']['rows']
engine = (ROOT / 'results/raw/qwen3.6-35b-a3b/gpu_1x_pro_6000_blackwell/nvfp4-1gpu/vllm-version.txt').read_text().strip().split()[-1]
captured = date.fromisoformat(summary['captured']).strftime('%b %-d, %Y')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': '#F3EDE3',
                     'axes.labelcolor': '#F3EDE3', 'xtick.color': '#C7C0B6',
                     'ytick.color': '#C7C0B6', 'font.size': 15})
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor='#141210')
fig.text(.06, .90, 'Qwen3.6-35B-A3B / RTX PRO 6000 Blackwell', fontsize=27, weight='bold')
fig.text(.06, .845, f'1 GPU · 96 GB · NVFP4 · vLLM {engine} · 128 input / 128 output tokens', fontsize=16)
ax = fig.add_axes([.19, .25, .45, .49], facecolor='#141210')
vals = [r['output_tps_mean'] for r in rows]
ax.barh([0, 1, 2], vals, color=['#087E8B', '#38A2AB', '#FD3300'], height=.55)
ax.set_yticks([0, 1, 2], ['1 request', '8 concurrent', '32 concurrent'])
ax.invert_yaxis()
ax.set_xlim(0, max(vals) * 1.2)
ax.set_xlabel('Mean aggregate output tokens / second', labelpad=20)
for i, v in enumerate(vals):
    ax.text(v + max(vals) * .015, i, f'{v:,.1f}', va='center', fontsize=22, weight='bold')
for side in ('top', 'right', 'left'):
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#5A5148')
ax.tick_params(axis='y', length=0, pad=12)
runs = sum(r['repeats'] for r in rows)
fig.text(.73, .67, f"${summary['usd_per_hour']:.2f} / hour", fontsize=25, weight='bold')
fig.text(.73, .60, f"${rows[-1]['usd_per_million_output']:.3f} / 1M output", fontsize=19)
fig.text(.73, .55, 'At measured c32 throughput', fontsize=13)
fig.text(.73, .44, '3 measured repeats', fontsize=20)
fig.text(.73, .38, f'Zero failures in {runs} runs', fontsize=17)
fig.text(.06, .105, f'Captured and price checked {captured} · Setup and idle billing excluded from token cost', fontsize=13)
fig.text(.06, .065, 'Short synthetic runs; aggregate throughput is not a single-user generation rate.', fontsize=13)
out = ROOT / 'qwen3.6-35b-a3b/images/1xPRO6000-nvfp4-vllm-showcase.png'
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, facecolor=fig.get_facecolor())
plt.close(fig)
base = Image.open(out).convert('RGBA')
logo = Image.open(ROOT / 'shared-images/mark-watermark-white.png').convert('RGBA')
alpha = logo.getchannel('A')
box = alpha.getbbox()
if box:
    alpha = alpha.crop(box)
height = round(base.height * .46)
alpha = alpha.resize((round(alpha.width * height / alpha.height), height), Image.Resampling.LANCZOS)
alpha = alpha.point(lambda x: round(x * .05))
stamp = Image.new('RGBA', alpha.size, 'white')
stamp.putalpha(alpha)
margin = round(base.width * .02)
base.alpha_composite(stamp, (base.width - stamp.width - margin, base.height - stamp.height - margin))
base.convert('RGB').save(out)
print(out)
