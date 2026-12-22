#!/usr/bin/env bash
# Verification pass for the 1x RTX PRO 4500 Blackwell Qwen3.6-35B-A3B NVFP4 page.
# 1) Replay the same benchmark (remote_pro4500_nvfp4.sh, unchanged flags) into a
#    separate OUTDIR on a fresh server start, and keep the vLLM server log.
# 2) Long context: try --max-model-len 131072, then 65536, then 32768 (same other
#    flags); keep the first that serves, record the KV cache capacity vLLM reports,
#    and time 32K (and ~120K when 131072 serves) input prompts.
# 3) Endpoint check: real chat completions through the OpenAI API, with and
#    without thinking.
# Env: SKU REVISION. Uses the model/image already pulled by step 1.
set -euo pipefail
SKU=${SKU:?}; REVISION=${REVISION:?}
REPO=nvidia/Qwen3.6-35B-A3B-NVFP4
IMG=${VLLM_IMAGE:-vllm/vllm-openai:v0.34.0}
BASE=$HOME/mc-bench/out/qwen3.6-35b-a3b/${SKU}
MODEL_DIR=$HOME/mc-bench/models/qwen3.6-35b-a3b
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
log(){ echo "[$(date -u +%H:%M:%S)] $*"; }

log "replay start"
VARIANT=nvfp4-1gpu-replay SKU=$SKU REVISION=$REVISION bash "$SCRIPT_DIR/remote_pro4500_nvfp4.sh"
log "replay done"

LC=$BASE/nvfp4-1gpu-longctx
mkdir -p "$LC"; rm -f "$LC/DONE" "$LC/FAIL"

serve_long() {
  sudo docker rm -f vllm-long >/dev/null 2>&1 || true
  sudo docker run -d --name vllm-long --gpus all --ipc=host --shm-size 16g \
    -p 127.0.0.1:8000:8000 \
    -v "$MODEL_DIR:/model:ro" "$IMG" \
    --model /model --served-model-name "$REPO" --trust-remote-code \
    --tensor-parallel-size 1 \
    --max-model-len "$1" --gpu-memory-utilization 0.92 \
    --max-num-batched-tokens 16384 \
    --limit-mm-per-prompt '{"image":0,"video":0}' \
    --reasoning-parser qwen3 \
    --no-enable-prefix-caching >/dev/null
  local i
  for i in $(seq 1 120); do
    curl -sf http://127.0.0.1:8000/v1/models >/dev/null && return 0
    sudo docker ps --format '{{.Names}}' | grep -q '^vllm-long$' || return 1
    sleep 5
  done
  return 1
}

LEN=""
for try in 131072 65536 32768; do
  T0=$(date +%s)
  log "long-context serve try max-model-len=$try"
  if serve_long "$try"; then LEN=$try; break; fi
  sudo docker logs --tail 80 vllm-long > "$LC/vllm-serve-${try}.fail.log" 2>&1 || true
done
if [[ -z "$LEN" ]]; then echo FAIL > "$LC/FAIL"; exit 1; fi
echo "$LEN" > "$LC/max-model-len.txt"
echo "ready_seconds $(( $(date +%s) - T0 )) (weights on disk, image pulled)" > "$LC/cold-start.txt"
sudo docker logs vllm-long 2>&1 | grep -E 'KV cache|Maximum concurrency|Available KV' > "$LC/kv-capacity.txt" || true
log "long-context server ready at $LEN"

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
if [[ "$LEN" -ge 131072 ]]; then bench long-120k-c1 120000 256 2 1; fi
log "long-context bench done"

chat() { # name thinking max_tokens prompt
  python3 - "$2" "$3" "$4" > "$LC/chat-$1.json" <<'PY'
import json,sys,urllib.request,time
think=sys.argv[1]=="on"
body={"model":"nvidia/Qwen3.6-35B-A3B-NVFP4","messages":[{"role":"user","content":sys.argv[3]}],
      "max_tokens":int(sys.argv[2]),"chat_template_kwargs":{"enable_thinking":think}}
t=time.time()
r=urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions",json.dumps(body).encode(),{"Content-Type":"application/json"}),timeout=600)
j=json.load(r); j["_client_seconds"]=round(time.time()-t,2); j["_enable_thinking"]=think; print(json.dumps(j,indent=1))
PY
}
chat math on 4000 "A GPU rents for \$0.92 per hour and serves 1000 output tokens per second. What does one million output tokens cost? Show the arithmetic and give the answer to three decimals."
chat code off 600 "Write a Python function that returns the n-th Fibonacci number iteratively, with a one-line docstring."
chat fact off 200 "In one sentence, what is NVFP4?"
log "chat done"

sudo docker logs vllm-long > "$LC/vllm-serve.log" 2>&1 || true
nvidia-smi > "$LC/nvidia-smi.txt"
sudo docker rm -f vllm-long >/dev/null 2>&1 || true
echo ok > "$LC/DONE"
log "VERIFY DONE"
