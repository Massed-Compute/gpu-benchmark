#!/usr/bin/env bash
# Verification pass for the 1x RTX PRO 6000 gpt-oss-120b page.
# 1) Replay the same benchmark (remote_repeats.sh, unchanged flags) into a
#    separate OUTDIR and keep the vLLM server log.
# 2) Long context: serve with --max-model-len 131072 (same other flags), record
#    the KV cache capacity vLLM reports, and time 32K and ~120K input prompts.
# 3) Endpoint check: a few real chat completions through the OpenAI API.
# Env: SKU REVISION. Uses the model/image already pulled by step 1.
set -euo pipefail
SKU=${SKU:?}; REVISION=${REVISION:?}
REPO=openai/gpt-oss-120b
IMG=vllm/vllm-openai:v0.32.0
BASE=$HOME/mc-bench/out/gpt-oss-120b/${SKU}
MODEL_DIR=$HOME/mc-bench/models/gpt-oss-120b
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }

log "replay start"
OUTDIR=$BASE/mxfp4-1gpu-replay SKU=$SKU REVISION=$REVISION bash ~/remote_repeats.sh
log "replay done"

LC=$BASE/mxfp4-1gpu-ctx131072
mkdir -p "$LC"; rm -f "$LC/DONE"
sudo docker rm -f vllm-long >/dev/null 2>&1 || true
T0=$(date +%s)
sudo docker run -d --name vllm-long --gpus all --ipc=host --shm-size 16g \
  -e VLLM_USE_FLASHINFER_SAMPLER=0 -p 127.0.0.1:8000:8000 \
  -v "$MODEL_DIR:/model:ro" "$IMG" \
  --model /model --served-model-name "$REPO" --trust-remote-code \
  --attention-backend TRITON_ATTN --tensor-parallel-size 1 \
  --max-model-len 131072 --gpu-memory-utilization 0.92 \
  --max-num-batched-tokens 16384 --kv-cache-dtype bfloat16 \
  --no-enable-prefix-caching >/dev/null
for i in $(seq 1 180); do curl -sf http://127.0.0.1:8000/v1/models >/dev/null && break; sleep 5; done
curl -sf http://127.0.0.1:8000/v1/models >/dev/null || { sudo docker logs vllm-long > "$LC/vllm-serve.fail.log" 2>&1; echo FAIL > "$LC/FAIL"; exit 1; }
echo "ready_seconds $(( $(date +%s) - T0 )) (weights on disk, image pulled)" > "$LC/cold-start.txt"
log "long-context server ready"

bench() { # name in out prompts conc
  sudo docker exec -e HF_HOME=/tmp/hf vllm-long vllm bench serve --base-url http://127.0.0.1:8000 \
    --backend openai --endpoint /v1/completions --model "$REPO" --tokenizer /model --trust-remote-code \
    --dataset-name random --random-input-len "$2" --random-output-len "$3" --num-prompts "$4" \
    --max-concurrency "$5" --ignore-eos --request-rate inf \
    --percentile-metrics ttft,tpot,itl,e2el --metric-percentiles 50,95,99 \
    --save-result --result-dir /tmp --result-filename "$1.json" > "$LC/$1.txt" 2>&1
  sudo docker cp "vllm-long:/tmp/$1.json" "$LC/$1.json"
}
bench long-32k-c1 32000 256 3 1
bench long-32k-c4 32000 256 8 4
bench long-120k-c1 120000 256 2 1
log "long-context bench done"

chat() { # name prompt
  python3 - "$2" > "$LC/chat-$1.json" <<'PY'
import json,sys,urllib.request,time
body={"model":"openai/gpt-oss-120b","messages":[{"role":"user","content":sys.argv[1]}],"max_tokens":800}
t=time.time()
r=urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",json.dumps(body).encode(),{"Content-Type":"application/json"}),timeout=300)
j=json.load(r); j["_client_seconds"]=round(time.time()-t,2); print(json.dumps(j,indent=1))
PY
}
chat math "A GPU rents for \$2.19 per hour and serves 1450 output tokens per second. What does one million output tokens cost? Show the arithmetic and give the answer to three decimals."
chat code "Write a Python function that returns the n-th Fibonacci number iteratively, with a one-line docstring."
chat fact "In one sentence, what is MXFP4?"
log "chat done"

sudo docker logs vllm-long > "$LC/vllm-serve.log" 2>&1 || true
nvidia-smi > "$LC/nvidia-smi.txt"
sudo docker rm -f vllm-long >/dev/null 2>&1 || true
echo ok > "$LC/DONE"
log "VERIFY DONE"
