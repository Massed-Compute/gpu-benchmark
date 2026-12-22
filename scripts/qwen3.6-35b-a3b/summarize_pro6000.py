#!/usr/bin/env python3
"""Recompute the PRO 6000 Qwen3.6-35B-A3B NVFP4 report from exact retained measurement files."""
import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'results/raw/qwen3.6-35b-a3b/gpu_1x_pro_6000_blackwell'
RATE = 2.19
PRICE_CHECKED = '2026-12-22'
REPO = 'nvidia/Qwen3.6-35B-A3B-NVFP4'
REVISION = '1355db6a052410cfd62085d94b58866fd0f2c3c5'


def engine(folder):
    text = (folder / 'engine.txt').read_text()
    assert f'revision={REVISION}' in text
    assert 'prefix_caching=off' in text
    digest = re.search(r'(sha256:[0-9a-f]{64})', text).group(1)
    max_len = int(re.search(r'^max_model_len=(\d+)', text, re.M).group(1))
    return text, digest, max_len


def peak_vram(folder):
    rows = list(csv.reader((folder / 'vram.csv').read_text().splitlines()))
    used = [float(r[1]) for r in rows if len(r) >= 3 and r[1].strip().replace('.', '').isdigit()]
    total = [float(r[2]) for r in rows if len(r) >= 3 and r[2].strip().replace('.', '').isdigit()]
    return dict(peak_used_mib=max(used), total_mib=max(total), samples=len(used))


def summarize(variant):
    folder = RAW / variant
    _, digest, max_len = engine(folder)
    rows = []
    for concurrency in (1, 8, 32):
        runs = [json.loads((folder / f'vllm-c{concurrency}-r{i}.json').read_text()) for i in (1, 2, 3)]
        for run in runs:
            assert run['failed'] == 0
            assert run['completed'] == concurrency * 5
            assert run['total_output_tokens'] == run['completed'] * 128
            assert run['output_throughput'] > 0
        rates = [run['output_throughput'] for run in runs]
        rate = statistics.mean(rates)
        rows.append(dict(concurrency=concurrency, repeats=3, requests=sum(r['completed'] for r in runs),
                         failed=sum(r['failed'] for r in runs), output_tps_mean=rate,
                         output_tps_sample_sd=statistics.stdev(rates), output_tps_min=min(rates),
                         output_tps_max=max(rates), run_output_tps=rates,
                         mean_run_median_ttft_ms=statistics.mean(r['median_ttft_ms'] for r in runs),
                         mean_run_p95_ttft_ms=statistics.mean(r['p95_ttft_ms'] for r in runs),
                         mean_run_median_tpot_ms=statistics.mean(r['median_tpot_ms'] for r in runs),
                         mean_run_p95_e2el_ms=statistics.mean(r['p95_e2el_ms'] for r in runs),
                         usd_per_million_output=RATE * 1_000_000 / (3600 * rate)))
    cold = (folder / 'cold-start.txt').read_text().split()[1]
    return dict(image_digest=digest, max_model_len=max_len, cold_start_seconds=int(cold),
                vram=peak_vram(folder), rows=rows)


def main():
    primary = summarize('nvfp4-1gpu')
    replay = summarize('nvfp4-1gpu-replay')
    assert primary['image_digest'] == replay['image_digest']
    summary = dict(model=REPO, revision=REVISION, image_digest=primary['image_digest'],
                   sku='gpu_1x_pro_6000_blackwell', captured=PRICE_CHECKED, price_checked=PRICE_CHECKED,
                   usd_per_hour=RATE, primary=primary, replay=replay)
    summary['replay_c32_delta_percent'] = (replay['rows'][-1]['output_tps_mean'] / primary['rows'][-1]['output_tps_mean'] - 1) * 100
    lc = RAW / 'nvfp4-1gpu-longctx'
    long = []
    if (lc / 'DONE').exists():
        for p in sorted(lc.glob('long-*.json')):
            run = json.loads(p.read_text())
            assert run['failed'] == 0
            long.append(dict(name=p.stem, completed=run['completed'], failed=run['failed'],
                             input_tokens_per_request=run['total_input_tokens'] / run['completed'],
                             output_tokens_per_request=run['total_output_tokens'] / run['completed'],
                             median_ttft_ms=run['median_ttft_ms'], median_e2el_ms=run['median_e2el_ms'],
                             output_tps=run['output_throughput']))
        summary['long_context'] = dict(max_model_len=int((lc / 'max-model-len.txt').read_text()),
                                       kv_capacity=(lc / 'kv-capacity.txt').read_text().strip().splitlines(),
                                       runs=long)
    out = ROOT / 'qwen3.6-35b-a3b/pro-6000-nvfp4-summary.json'
    out.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(dict(output=str(out.relative_to(ROOT)), measured_runs=18, failed=0,
                          c1=primary['rows'][0]['output_tps_mean'], c8=primary['rows'][1]['output_tps_mean'],
                          c32=primary['rows'][2]['output_tps_mean'],
                          usd_per_m_c32=primary['rows'][2]['usd_per_million_output'],
                          peak_vram_mib=primary['vram']['peak_used_mib'], cold_s=primary['cold_start_seconds'],
                          replay_delta_percent=summary['replay_c32_delta_percent'])))


if __name__ == '__main__':
    main()
