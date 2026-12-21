#!/usr/bin/env bash
# Muse-Glimmer-1.5-30B vLLM throughput bench, one SKU + one weight variant per run.
# usage: bash run_bench.sh <sku> <bf16|nvfp4>
# Needs Docker + NVIDIA container toolkit. Removes any existing container named 'vb'.
# If FP8 KV fails it retries with the default KV cache; kv.txt records which one ran.
# Writes ~/results/muse-glimmer-1.5-30b/<sku>-<variant>/ ; DONE only after every concurrency succeeded.
set -euo pipefail
SKU=${1:?usage: run_bench.sh <sku> <bf16|nvfp4>}
VAR=${2:?usage: run_bench.sh <sku> <bf16|nvfp4>}
[[ "$SKU" =~ ^[A-Za-z0-9_]+$ ]] || { echo "bad sku"; exit 2; }
case "$VAR" in
  bf16)  MODEL=meta-models/Muse-Glimmer-1.5-30B;       REV=4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa ;;
  nvfp4) MODEL=meta-models/Muse-Glimmer-1.5-30B-NVFP4; REV=10be8b0abc62ea899ac715f7d9ad29517b203604 ;;
  *) echo "bad variant"; exit 2 ;;
esac
# vLLM nightly built from main commit 5abeebdb5b (contains "[Model] Add Muse Glimmer 1.5 support" #75696).
IMG=vllm/vllm-openai@sha256:f0c97be473128998c07e70b85dc8afb30dd36654637087d7900a3d96908faabf
KV=${KV:-fp8}
OUT="$HOME/results/muse-glimmer-1.5-30b/${SKU}-${VAR}"
mkdir -p "$OUT" "$HOME/.cache/huggingface"
rm -f "$OUT/DONE"
exec > >(tee -a "$OUT/bench.log") 2>&1
echo "start $(date -u +%FT%TZ) sku=$SKU var=$VAR model=$MODEL rev=$REV kv=$KV"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv | tee "$OUT/gpu.txt"
sudo docker pull -q "$IMG"
sudo docker rm -f vb >/dev/null 2>&1 || true
SMI=""
cleanup() { [[ -n "$SMI" ]] && kill "$SMI" 2>/dev/null; sudo docker rm -f vb >/dev/null 2>&1; return 0; }
trap cleanup EXIT
serve() {
  sudo docker run -d --name vb --gpus all --ipc=host --shm-size 16g -p 127.0.0.1:8000:8000 \
    -e VLLM_ENGINE_READY_TIMEOUT_S=3600 \
    -v "$HOME/.cache/huggingface:/root/.cache/huggingface" \
    "$IMG" --model "$MODEL" --revision "$REV" --served-model-name muse \
    --max-model-len 8192 --gpu-memory-utilization 0.92 --max-num-batched-tokens 16384 --no-enable-prefix-caching \
    --kv-cache-dtype "$1" --limit-mm-per-prompt '{"image":0,"video":0}' >/dev/null
  for i in $(seq 1 720); do
    curl -sf http://127.0.0.1:8000/v1/models >/dev/null && return 0
    sudo docker ps -q -f name=vb | grep -q . || return 1
    sleep 10
  done
  return 1
}
if ! serve "$KV"; then
  sudo docker logs vb > "$OUT/vllm-serve-failed-kv-$KV.log" 2>&1 || true
  sudo docker rm -f vb >/dev/null 2>&1 || true
  echo "serve failed with kv=$KV; retrying with kv=auto"
  KV=auto
  serve auto || { sudo docker logs vb > "$OUT/vllm-serve-failed-kv-auto.log" 2>&1; echo FAILED; exit 1; }
fi
echo "kv_cache_dtype_used=$KV" | tee "$OUT/kv.txt"
sudo docker exec vb vllm --version | tee "$OUT/vllm-version.txt"
sudo docker image inspect "$IMG" --format '{{json .RepoDigests}}' | tee "$OUT/image-digest.txt"
# Sanity check: the model must answer a real prompt coherently before it is timed.
curl -sf http://127.0.0.1:8000/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"muse","messages":[{"role":"user","content":"In two sentences, explain why the sky is blue."}],"max_tokens":600,"temperature":0,"chat_template_kwargs":{"reasoning_effort":"low"}}' | tee "$OUT/smoke.json"
echo
for C in 1 8 16 32 64; do
  if [[ $C == 32 ]]; then
    (while true; do nvidia-smi >> "$OUT/nvidia-smi.txt"; echo >> "$OUT/nvidia-smi.txt"; sleep 2; done) &
    SMI=$!
  fi
  sudo docker exec vb vllm bench serve --base-url http://127.0.0.1:8000 --backend openai \
    --endpoint /v1/completions --model muse --tokenizer "$MODEL" \
    --dataset-name random --random-input-len 128 --random-output-len 128 \
    --num-prompts $((C*5)) --max-concurrency $C --request-rate inf --ignore-eos \
    --save-result --result-dir /tmp --result-filename vllm-c$C.json > "$OUT/vllm-c$C.txt" 2>&1
  sudo docker cp vb:/tmp/vllm-c$C.json "$OUT/vllm-c$C.json"
  python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); sys.exit(r["failed"]!=0 or r["completed"]!=int(sys.argv[2]))' \
    "$OUT/vllm-c$C.json" $((C*5)) || { echo "FAILED: request errors at c$C"; exit 1; }
  if [[ $C == 32 ]]; then kill $SMI 2>/dev/null || true; wait $SMI 2>/dev/null || true; fi
  grep -E "Output token throughput|Median TTFT" "$OUT/vllm-c$C.txt" | sed "s/^/c$C /"
done
sudo docker logs vb > "$OUT/vllm-serve.log" 2>&1
sudo docker rm -f vb >/dev/null
touch "$OUT/DONE"
echo "done $(date -u +%FT%TZ)"
