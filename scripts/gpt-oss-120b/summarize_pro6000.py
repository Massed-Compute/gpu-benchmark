#!/usr/bin/env python3
"""Recompute the PRO 6000 report from exact retained measurement files."""
import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'results/raw/gpt-oss-120b/gpu_1x_pro_6000_blackwell'
RATE = 2.19
REVISION = 'b5c939de8f754692c1647ca79fbf85e8c1e70f8a'
DIGEST = 'sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34'


def summarize(variant):
    folder = RAW / variant
    metadata = (folder / 'engine.txt').read_text()
    assert REVISION in metadata and DIGEST in metadata
    assert 'prefix_caching=off' in metadata and 'max_model_len=8192' in metadata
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
                         mean_run_p95_e2el_ms=statistics.mean(r['p95_e2el_ms'] for r in runs),
                         usd_per_million_output=RATE * 1_000_000 / (3600 * rate)))
    return rows


def main():
    summary = dict(model='openai/gpt-oss-120b', revision=REVISION, image_digest=DIGEST,
                   sku='gpu_1x_pro_6000_blackwell', captured='2026-12-02', price_checked='2026-12-03',
                   usd_per_hour=RATE, primary=summarize('mxfp4-1gpu'), replay=summarize('mxfp4-1gpu-replay'))
    summary['replay_c32_delta_percent'] = (summary['replay'][-1]['output_tps_mean'] / summary['primary'][-1]['output_tps_mean'] - 1) * 100
    long = []
    for name in ('long-32k-c1', 'long-32k-c4', 'long-120k-c1'):
        run = json.loads((RAW / 'mxfp4-1gpu-ctx131072' / (name + '.json')).read_text())
        assert run['failed'] == 0
        long.append(dict(name=name, completed=run['completed'], failed=run['failed'],
                         input_tokens_per_request=run['total_input_tokens']/run['completed'],
                         output_tokens_per_request=run['total_output_tokens']/run['completed'],
                         median_ttft_ms=run['median_ttft_ms'], median_e2el_ms=run['median_e2el_ms']))
    summary['long_context'] = long
    out = ROOT / 'gpt-oss-120b/pro-6000-summary.json'
    out.write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(dict(output=str(out), measured_runs=18, failed=0,
                          primary_c32_tps=summary['primary'][-1]['output_tps_mean'],
                          replay_delta_percent=summary['replay_c32_delta_percent'])))


if __name__ == '__main__':
    main()
