# Pinned manual setup: gpt-oss-120b on one PRO 6000

This reproduces the **8,192-token serving configuration** used for the throughput measurements. It requires a Linux VM with one RTX PRO 6000 Blackwell 96 GB, enough disk for the image and model, working NVIDIA drivers, Docker, and NVIDIA Container Toolkit. Confirm `nvidia-smi` and Docker GPU access before proceeding. The captured image was Ubuntu Server 24.04 with drivers. A general Ubuntu image without GPU-container support needs that prerequisite installed first.

The commands below use the exact recorded container digest and model revision. The serving flags match the retained capture; this presentation of the recipe has been checked against the runner, while the original runner and replay were the paths executed on the capture machines.

## Download the pinned weights

Run on your selected VM:

```bash
export BENCH_IMAGE='vllm/vllm-openai@sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34'
export BENCH_REVISION='b5c939de8f754692c1647ca79fbf85e8c1e70f8a'
export BENCH_MODEL_DIR="$HOME/models/gpt-oss-120b-$BENCH_REVISION"
mkdir -p "$BENCH_MODEL_DIR"
sudo docker pull "$BENCH_IMAGE"
sudo docker run --rm --entrypoint python3 \
  -e BENCH_REVISION="$BENCH_REVISION" \
  -v "$BENCH_MODEL_DIR:/model" \
  "$BENCH_IMAGE" -c 'import os; from huggingface_hub import snapshot_download; snapshot_download("openai/gpt-oss-120b", revision=os.environ["BENCH_REVISION"], local_dir="/model", ignore_patterns=["original/**", "metal/**"])'
```

This is the public official checkpoint. No Hugging Face token is embedded in the commands.

## Start the endpoint on localhost

```bash
sudo docker run -d --name pro6000-gptoss120 --gpus all --ipc=host --shm-size 16g \
  -e VLLM_USE_FLASHINFER_SAMPLER=0 \
  -p 127.0.0.1:8000:8000 \
  -v "$BENCH_MODEL_DIR:/model:ro" \
  "$BENCH_IMAGE" \
  --model /model --served-model-name openai/gpt-oss-120b \
  --trust-remote-code --attention-backend TRITON_ATTN \
  --tensor-parallel-size 1 --max-model-len 8192 \
  --gpu-memory-utilization 0.92 --max-num-batched-tokens 16384 \
  --kv-cache-dtype bfloat16 --no-enable-prefix-caching
sudo docker logs --tail 60 pro6000-gptoss120
```

Wait for the server's ready message. The captured 80–91 second startup times had weights and the image already downloaded. This is not a promise of total setup time. A name conflict means a container of that name already exists; inspect it before stopping or replacing anything.

## Reach it through an SSH tunnel

From your own computer, substitute the IP and key for your VM:

```bash
ssh -i /path/to/your/key -N -L 8000:127.0.0.1:8000 Ubuntu@YOUR_VM_IP
```

Leave the tunnel open. In another local terminal:

```python
import json
from urllib.request import Request, urlopen

with urlopen('http://127.0.0.1:8000/v1/models', timeout=30) as response:
    print(json.load(response))

payload = {
    'model': 'openai/gpt-oss-120b',
    'messages': [{'role': 'user', 'content': 'Write a Python function that returns the larger of two integers.'}],
    'max_tokens': 2048,
    'temperature': 0,
}
request = Request('http://127.0.0.1:8000/v1/chat/completions',
                  data=json.dumps(payload).encode(),
                  headers={'Content-Type': 'application/json'})
with urlopen(request, timeout=180) as response:
    result = json.load(response)
print(result['choices'][0]['message'])
print('finish_reason:', result['choices'][0]['finish_reason'])
print('usage:', result.get('usage'))
```

Reasoning tokens consume the output budget. A response ending with `length` may exhaust its budget before producing a useful final answer; inspect it rather than treating a successful HTTP response as a quality pass. The localhost binding plus SSH tunnel keeps the unauthenticated endpoint off the public network.

## Reproduce the measured runs

Use [remote_repeats.sh](../scripts/gpt-oss-120b/remote_repeats.sh) with the exact SKU, revision and pinned image. The runner starts its own server named `vllm-bench` on port 8000. Use an otherwise idle disposable benchmark VM; do not run it beside another service on that port. Preserve its logs and native JSON before removing the VM. It may retry at a lower context limit if startup fails; record the actual value in `max-model-len.txt` and do not label such a retry as the original 8,192-token capture.

The [long-context runner](../scripts/gpt-oss-120b/remote_verify.sh) is a separate experiment. Its 131,072 configured limit does not mean the reported throughput table used 131K prompts: that table used 128-token prompts and an 8,192 context limit. The longest retained prompt test was 120,000 input tokens.

Stop the instance through the marketplace when you are finished; stopping a container alone does not stop VM billing. Review the current price and applicable confirmation before launching or terminating a VM.
