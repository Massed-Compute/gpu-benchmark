import argparse, csv, json, math
from datetime import datetime
from pathlib import Path
import config as cfg

def summarize(run, samples, start, prepared, end, bill=None):
    def check(ok):
        if not ok:
            raise ValueError('Incomplete or inconsistent benchmark input')
    check(start <= prepared < end and 0 < run['training_seconds'] <= end-prepared+1)
    check(run['model_revision']==cfg.MODEL_SHA and run['dataset_revision']==cfg.DATA_SHA)
    check(run['world_size']==cfg.WORLD and run['samples']==cfg.WORLD*cfg.STEPS)
    check(len(run['source_rows'])==len(set(run['source_rows']))==run['samples'])
    check(run['sequence_length']==cfg.WIDTH and run['warmup_steps']==cfg.WARMUP)
    check(len(run['steps'])==cfg.STEPS and all(math.isfinite(v['mean_loss']) and v['step']==i+1 for i,v in enumerate(run['steps'])))
    check(0 < run['steady_seconds'] < run['training_seconds'])
    check(math.isclose(run['training_samples_s'],run['samples']/run['training_seconds']))
    check(math.isclose(run['steady_samples_s'],(cfg.STEPS-cfg.WARMUP)*cfg.WORLD/run['steady_seconds']))
    peaks = [0]*cfg.WORLD
    active = set()
    for row in samples:
        idx = int(row[1])
        check(0<=idx<cfg.WORLD and 'A100-SXM4-80GB' in row[2])
        check(0<=int(row[3])<=int(row[4]) and 76800<=int(row[4])<=81920)
        check(0<=int(row[5])<=100)
        peaks[idx] = max(peaks[idx], int(row[3]))
        if int(row[5])>0:
            active.add(idx)
    check(len(active)==cfg.WORLD and min(peaks)>0)
    check(len(run['peak_allocated_bytes'])==cfg.WORLD and min(run['peak_allocated_bytes'])>0)
    result = dict(setup_seconds=prepared-start, cold_job_seconds=end-start,
                  training_seconds=run['training_seconds'], samples=run['samples'],
                  samples_s=run['training_samples_s'], steady_samples_s=run['steady_samples_s'],
                  peak_vram_sampled_GiB=[m/1024 for m in peaks],
                  peak_pytorch_allocated_GiB=[m/2**30 for m in run['peak_allocated_bytes']])
    if bill:
        rate, on, off = bill
        rate = float(rate)
        on,off = map(datetime.fromisoformat, (on,off))
        check(on.tzinfo and off.tzinfo and on.timestamp() <= start and off.timestamp() >= end and math.isfinite(rate) and rate>0)
        elapsed = (off-on).total_seconds()
        result.update(node_usd_per_hour=rate, billing_start=on.isoformat(), billing_end=off.isoformat(),
                      billable_seconds=elapsed, total_node_cost_usd=rate*elapsed/3600,
                      training_only_cost_usd=rate*run['training_seconds']/3600)
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('--bill', nargs=3, metavar=('USD_HR','START_ISO','END_ISO'))
    args = parser.parse_args()
    path = args.directory
    stamps = [float((path/(key+'.epoch')).read_text()) for key in ('start','prepared','end')]
    with (path/'nvidia-smi.txt').open() as src:
        data = summarize(json.loads((path/'training.json').read_text()), csv.reader(src,skipinitialspace=True), *stamps, bill=args.bill)
    out = json.dumps(data,indent=2,allow_nan=False)+'\n'
    (path/('billed.json' if args.bill else 'capture.json')).write_text(out)
    print(out)
