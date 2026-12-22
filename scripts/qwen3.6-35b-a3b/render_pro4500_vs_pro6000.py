#!/usr/bin/env python3
"""Compare the two NVFP4 captures (PRO 4500, PRO 6000) from their summary files; never edit captured results."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
load = lambda n: json.loads((ROOT / f'qwen3.6-35b-a3b/{n}').read_text())
a, b = load('pro-4500-summary.json'), load('pro-6000-nvfp4-summary.json')
assert a['revision'] == b['revision'] and a['primary']['image_digest'] == b['primary']['image_digest']
ra, rb = a['primary']['rows'], b['primary']['rows']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': '#F3EDE3', 'axes.labelcolor': '#F3EDE3',
                     'xtick.color': '#C7C0B6', 'ytick.color': '#F3EDE3', 'font.size': 15})
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor='#141210')
fig.text(.06, .90, 'Qwen3.6-35B-A3B NVFP4: RTX PRO 4500 vs RTX PRO 6000', fontsize=27, weight='bold')
fig.text(.06, .845, '1 GPU each · same weights, container and flags · 128 input / 128 output tokens', fontsize=16)
def panel(box, va, vb, title, fmt):
    ax = fig.add_axes(box, facecolor='#141210')
    top = max(va + vb)
    for i, (x, y) in enumerate(zip(va, vb)):
        for off, v, c in ((-.2, x, '#38A2AB'), (.2, y, '#FD3300')):
            ax.barh(i + off, v, color=c, height=.36)
            ax.text(v + top * .02, i + off, fmt(v), va='center', fontsize=17, weight='bold')
    ax.set_yticks(range(3), ['1 request', '8 concurrent', '32 concurrent']); ax.invert_yaxis()
    ax.set_xlim(0, top * 1.25); ax.set_xticks([]); ax.set_title(title, loc='left', fontsize=17, pad=14)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(axis='y', length=0, pad=10)
panel([.15, .24, .34, .48], [r['output_tps_mean'] for r in ra], [r['output_tps_mean'] for r in rb], 'Output tokens / second, all requests', lambda v: f'{v:,.0f}')
panel([.63, .24, .31, .48], [r['usd_per_million_output'] for r in ra], [r['usd_per_million_output'] for r in rb], 'Compute $ / 1M output tokens', lambda v: f'${v:.2f}' if v >= 1 else f'${v:.3f}')
for x, c, t in ((.06, '#38A2AB', f"PRO 4500, 32 GB, ${a['usd_per_hour']:.2f}/hour"), (.36, '#FD3300', f"PRO 6000, 96 GB, ${b['usd_per_hour']:.2f}/hour")):
    fig.patches.append(plt.Rectangle((x, .158), .012, .02, transform=fig.transFigure, color=c))
    fig.text(x + .02, .16, t, fontsize=16)
fig.text(.06, .095, 'Means of 3 measured runs, zero failed requests. Captured Dec 7 (PRO 4500) and Dec 22, 2026 (PRO 6000), one host each.', fontsize=13)
fig.text(.06, .06, 'Short synthetic runs. Cost assumes a busy GPU; setup and idle billing excluded.', fontsize=13)
out = ROOT / 'qwen3.6-35b-a3b/images/pro4500-vs-pro6000-nvfp4.png'
fig.savefig(out, facecolor=fig.get_facecolor()); plt.close(fig)
base = Image.open(out).convert('RGBA')
alpha = Image.open(ROOT / 'shared-images/mark-watermark-white.png').convert('RGBA').getchannel('A')
alpha = alpha.crop(alpha.getbbox()); h = round(base.height * .46)
alpha = alpha.resize((round(alpha.width * h / alpha.height), h), Image.Resampling.LANCZOS).point(lambda x: round(x * .05))
stamp = Image.new('RGBA', alpha.size, 'white'); stamp.putalpha(alpha); m = round(base.width * .02)
base.alpha_composite(stamp, (base.width - stamp.width - m, base.height - stamp.height - m))
base.convert('RGB').save(out); print(out.name)
