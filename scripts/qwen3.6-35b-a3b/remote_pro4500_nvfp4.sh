#!/usr/bin/env bash
# nvidia/Qwen3.6-35B-A3B-NVFP4 (ModelOpt mixed precision: experts/lm_head NVFP4 W4A16, attention FP8).
# One RTX PRO 4500 Blackwell 32 GB. Text only (image/video inputs disabled), prefix caching off.
# Headline is sustained output token throughput from vllm bench serve
# (random 128 in / 128 out, ignore-eos). c1, c8, and c32 share one server.
# The clock is client wall time against that server, including HTTP.
# One warmup pass, REPEATS timed passes (default 3), cold-start load time,
# a VRAM sampler for the whole run, and p50/p95/p99 TTFT/TPOT/ITL/E2EL.
# Same harness as scripts/gpt-oss-120b/remote_repeats.sh; serve flags differ (see engine.txt).
# Env: SKU REVISION. Token file, if present, is ~/.cache/huggingface/token mode 600.
set -euo pipefail
SKU=${SKU:?set SKU}
REPO=${REPO:-nvidia/Qwen3.6-35B-A3B-NVFP4}
REVISION=${REVISION:?set REVISION}
VLLM_IMAGE=${VLLM_IMAGE:-vllm/vllm-openai:v0.34.0}
MAX_LEN=${MAX_LEN:-8192}
TP=${TP:-1}
REPEATS=${REPEATS:-3}
VARIANT=${VARIANT:-nvfp4-1gpu}
OUTDIR=${OUTDIR:-$HOME/mc-bench/out/qwen3.6-35b-a3b/${SKU}/${VARIANT}}
LOGDIR=$HOME/mc-bench/logs/qwen3.6-35b-a3b
MODEL_DIR=${MODEL_DIR:-$HOME/mc-bench/models/qwen3.6-35b-a3b}
export REPO REVISION OUTDIR SKU REPEATS
mkdir -p "$OUTDIR" "$MODEL_DIR" "$LOGDIR" "$HOME/.cache/huggingface"
rm -f "$OUTDIR/DONE" "$OUTDIR/FAIL" "$OUTDIR"/*fail.log
if [[ -f "$HOME/.cache/huggingface/token" ]]; then
  chmod 600 "$HOME/.cache/huggingface/token"
  mode=$(stat -c %a "$HOME/.cache/huggingface/token")
  if [[ "$mode" != "600" ]]; then
    echo "huggingface token mode is not 600" >&2
    exit 1
  fi
fi

log(){ echo "[$(date -u +%H:%M:%S)] $*"; }

if ! command -v docker >/dev/null; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io curl ca-certificates
  sudo systemctl enable --now docker
fi
if ! sudo docker info >/dev/null 2>&1; then
  sudo systemctl enable --now docker
fi
if ! sudo docker info 2>/dev/null | grep -qi nvidia; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq nvidia-container-toolkit
  sudo nvidia-ctk runtime configure --runtime=docker
  sudo systemctl restart docker
fi

log "pull $VLLM_IMAGE"
sudo docker pull "$VLLM_IMAGE"

if [[ ! -f "$MODEL_DIR/.revision" ]] || [[ "$(cat "$MODEL_DIR/.revision")" != "$REVISION" ]]; then
  log "snapshot $REPO@$REVISION"
  sudo docker run --rm --entrypoint python3 \
    -e REPO="$REPO" -e REVISION="$REVISION" \
    -v "$HOME/.cache/huggingface:/root/.cache/huggingface" \
    -v "$MODEL_DIR:/model" \
    "$VLLM_IMAGE" -c 'from huggingface_hub import snapshot_download; import os; snapshot_download(os.environ["REPO"], revision=os.environ["REVISION"], local_dir="/model")'
  echo "$REVISION" > "$MODEL_DIR/.revision"
fi

{
  echo "image=$VLLM_IMAGE"
  echo "digests=$(sudo docker image inspect --format '{{json .RepoDigests}}' "$VLLM_IMAGE")"
  echo "revision=$REVISION"
  echo "sku=$SKU"
  echo "variant=$VARIANT"
  echo "tensor_parallel=$TP"
  echo "max_model_len=$MAX_LEN"
  echo "prefix_caching=off"
  echo "kv_cache_dtype=auto"
  echo "attention_backend=auto"
  echo "mm_inputs=disabled (limit image=0 video=0)"
  echo "gpu_memory_utilization=0.92"
  echo "max_num_batched_tokens=16384"
  echo "quantization=modelopt_fp4 (nvfp4)"
} | tee "$OUTDIR/engine.txt"
find "$MODEL_DIR" -name '*.safetensors' -printf '%s\n' | awk '{s+=$1} END {printf "safetensors_bytes %d\n", s}' | tee -a "$OUTDIR/engine.txt"

start_serve() {
  local len="$1"
  sudo docker rm -f vllm-bench >/dev/null 2>&1 || true
  log "serve len=$len tp=$TP kv=auto prefix-cache off"
  sudo docker run -d --name vllm-bench --gpus all --ipc=host --shm-size 16g \
    -p 127.0.0.1:8000:8000 \
    -v "$MODEL_DIR:/model:ro" \
    -v "$HOME/.cache/huggingface:/root/.cache/huggingface:ro" \
    "$VLLM_IMAGE" \
    --model /model \
    --served-model-name "$REPO" \
    --trust-remote-code \
    --tensor-parallel-size "$TP" \
    --max-model-len "$len" \
    --gpu-memory-utilization 0.92 \
    --max-num-batched-tokens 16384 \
    --limit-mm-per-prompt '{"image":0,"video":0}' \
    --reasoning-parser qwen3 \
    --no-enable-prefix-caching
}

wait_ready() {
  local i
  for i in $(seq 1 180); do
    if curl -sf http://127.0.0.1:8000/v1/models >/dev/null; then
      return 0
    fi
    if ! sudo docker ps --format '{{.Names}}' | grep -q '^vllm-bench$'; then
      return 1
    fi
    sleep 10
  done
  return 1
}

USED_LEN="$MAX_LEN"
T0=$(date +%s)
start_serve "$USED_LEN"
if ! wait_ready; then
  sudo docker logs --tail 200 vllm-bench >"$LOGDIR/vllm-serve-8192.fail.log" 2>&1 || true
  log "8192 did not stay up; retry 4096 once"
  USED_LEN=4096
  start_serve "$USED_LEN"
  if ! wait_ready; then
    sudo docker logs --tail 300 vllm-bench >"$LOGDIR/vllm-serve.fail.log" 2>&1 || true
    rm -f "$OUTDIR"/*fail.log
    echo FAIL >"$OUTDIR/FAIL"
    exit 1
  fi
fi
echo "$USED_LEN" >"$OUTDIR/max-model-len.txt"
echo "cold_start_seconds $(( $(date +%s) - T0 )) (docker run to /v1/models ready; weights already on local disk; image already pulled)" >"$OUTDIR/cold-start.txt"
sed -i "s/^max_model_len=.*/max_model_len=${USED_LEN}/" "$OUTDIR/engine.txt"
sudo docker exec vllm-bench vllm --version >"$OUTDIR/vllm-version.txt" 2>&1 || true
log VLLM_READY

nvidia-smi >"$OUTDIR/nvidia-smi.txt"
(
  for _ in $(seq 1 1200); do
    line=$(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits 2>/dev/null || true)
    util=${line%%,*}
    util=${util// /}
    if [[ "${util:-0}" =~ ^[0-9]+$ ]] && [[ "$util" -ge 20 ]]; then
      nvidia-smi >"$OUTDIR/nvidia-smi.txt.tmp" && mv "$OUTDIR/nvidia-smi.txt.tmp" "$OUTDIR/nvidia-smi.txt"
    fi
    sleep 2
  done
) >/dev/null 2>&1 &
SMI_PID=$!
(
  while true; do
    echo "$(date -u +%H:%M:%S),$(nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits)"
    sleep 1
  done
) >"$OUTDIR/vram.csv" 2>/dev/null &
VRAM_PID=$!

bench_json_ok() {
  sudo docker exec -e BENCH_JSON="$1" vllm-bench python3 -c '
import json, os, sys
path = os.environ["BENCH_JSON"]
try:
    with open(path) as handle:
        data = json.load(handle)
except Exception:
    sys.exit(1)
sys.exit(0 if data.get("failed") == 0 else 1)
'
}

bench_one() {
  local conc="$1"
  local tag="$2"
  local prompts=$(( conc * 5 ))
  local comp="/tmp/vllm-c${conc}-${tag}.json"
  local chat="/tmp/vllm-c${conc}-${tag}-chat.json"
  local comp_rc=0
  log "bench c${conc} ${tag} prompts=${prompts}"
  sudo docker exec -e HF_HOME=/tmp/hfhome -e HF_HUB_CACHE=/tmp/hfhome/hub vllm-bench vllm bench serve \
    --base-url http://127.0.0.1:8000 \
    --backend openai \
    --endpoint /v1/completions \
    --model "$REPO" \
    --tokenizer /model \
    --trust-remote-code \
    --dataset-name random \
    --random-input-len 128 \
    --random-output-len 128 \
    --num-prompts "$prompts" \
    --max-concurrency "$conc" \
    --ignore-eos \
    --request-rate inf \
    --percentile-metrics ttft,tpot,itl,e2el \
    --metric-percentiles 50,95,99 \
    --save-result \
    --result-dir /tmp \
    --result-filename "vllm-c${conc}-${tag}.json" || comp_rc=$?
  if [[ "$comp_rc" -ne 0 ]] || ! bench_json_ok "$comp"; then
    sudo docker exec vllm-bench rm -f "$comp"
    log "completions failed; chat endpoint c${conc}"
    sudo docker exec -e HF_HOME=/tmp/hfhome -e HF_HUB_CACHE=/tmp/hfhome/hub vllm-bench vllm bench serve \
      --base-url http://127.0.0.1:8000 \
      --backend openai-chat \
      --endpoint /v1/chat/completions \
      --model "$REPO" \
      --tokenizer /model \
      --trust-remote-code \
      --dataset-name random \
      --random-input-len 128 \
      --random-output-len 128 \
      --num-prompts "$prompts" \
      --max-concurrency "$conc" \
      --ignore-eos \
      --request-rate inf \
      --percentile-metrics ttft,tpot,itl,e2el \
    --metric-percentiles 50,95,99 \
    --save-result \
      --result-dir /tmp \
      --result-filename "vllm-c${conc}-${tag}-chat.json"
    if ! bench_json_ok "$chat"; then
      log "chat result failed c${conc}"
      exit 1
    fi
    sudo docker cp "vllm-bench:${chat}" "$OUTDIR/vllm-c${conc}-${tag}.json"
  else
    sudo docker cp "vllm-bench:${comp}" "$OUTDIR/vllm-c${conc}-${tag}.json"
  fi
}

for c in 1 8 32; do bench_one "$c" warmup; done
for r in $(seq 1 "$REPEATS"); do
  for c in 1 8 32; do bench_one "$c" "r${r}"; done
done

kill "$SMI_PID" "$VRAM_PID" 2>/dev/null || true
wait "$SMI_PID" "$VRAM_PID" 2>/dev/null || true
rm -f "$OUTDIR/nvidia-smi.txt.tmp"
if [[ ! -s "$OUTDIR/nvidia-smi.txt" ]]; then
  nvidia-smi >"$OUTDIR/nvidia-smi.txt" || true
fi

python3 - <<'PY'
import json, os
from pathlib import Path
out = Path(os.environ["OUTDIR"])
ok = True
reps = int(os.environ.get("REPEATS", "3"))
for conc, r in [(c, r) for r in range(1, reps + 1) for c in (1, 8, 32)]:
    p = out / f"vllm-c{conc}-r{r}.json"
    if not p.exists() or p.stat().st_size < 50:
        print("missing", p.name)
        ok = False
        continue
    data = json.loads(p.read_text())
    thr = data.get("output_throughput")
    failed = data.get("failed")
    completed = data.get("completed")
    total_output_tokens = data.get("total_output_tokens")
    print(f"c{conc} r{r} output_throughput {thr} completed {completed} failed {failed}")
    if (
        not thr
        or failed != 0
        or completed != conc * 5
        or total_output_tokens != conc * 5 * 128
    ):
        ok = False
if not ok:
    raise SystemExit(1)
PY

rm -f "$OUTDIR"/*fail.log
echo ok >"$OUTDIR/DONE"
sudo docker logs vllm-bench > "$OUTDIR/vllm-serve.log" 2>&1 || true
sudo docker rm -f vllm-bench >/dev/null 2>&1 || true
log "DONE $OUTDIR"
