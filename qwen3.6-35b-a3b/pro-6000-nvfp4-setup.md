# Pinned manual setup: Qwen3.6-35B-A3B NVFP4 on one PRO 6000

This reproduces the **8,192-token serving configuration** used for the throughput measurements. It requires a Linux VM with one RTX PRO 6000 Blackwell 96 GB, enough disk for the vLLM image and the 23.4 GB of weights, working NVIDIA drivers, Docker, and NVIDIA Container Toolkit. Confirm `nvidia-smi` and Docker GPU access before proceeding. The capture ran on Ubuntu 24.04 with NVIDIA drivers installed; `nvidia-smi.txt` records NVIDIA driver 595.91.07 and CUDA 13.2. A general Ubuntu image without GPU-container support needs that prerequisite installed first.

The commands below use the exact recorded container digest and model revision. The serving flags match the retained capture; this presentation of the recipe has been checked against the runner, while the original runner and replay were the paths executed on the capture machine.

## Download the pinned weights

Run on your selected VM:

```bash
export BENCH_IMAGE='vllm/vllm-openai@sha256:20fdb089454afbb324efa4110a2c025ff7b27cc1a086e07aa580b18df8ad1ce1'
export BENCH_REVISION='1355db6a052410cfd62085d94b58866fd0f2c3c5'
export BENCH_MODEL_DIR="$HOME/models/qwen3.6-35b-a3b-nvfp4-$BENCH_REVISION"
mkdir -p "$BENCH_MODEL_DIR"
sudo docker pull "$BENCH_IMAGE"
sudo docker run --rm --entrypoint python3 \
  -e BENCH_REVISION="$BENCH_REVISION" \
  -v "$BENCH_MODEL_DIR:/model" \
  "$BENCH_IMAGE" -c 'import os; from huggingface_hub import snapshot_download; snapshot_download("nvidia/Qwen3.6-35B-A3B-NVFP4", revision=os.environ["BENCH_REVISION"], local_dir="/model")'
```

This is a public, ungated checkpoint. No Hugging Face token is embedded in the commands. In the capture, the image pull took 115 seconds and the 23.4 GB download took 142 seconds.

## Start the endpoint on localhost

```bash
sudo docker run -d --name pro6000-qwen36 --gpus all --ipc=host --shm-size 16g \
  -p 127.0.0.1:8000:8000 \
  -v "$BENCH_MODEL_DIR:/model:ro" \
  "$BENCH_IMAGE" \
  --model /model --served-model-name nvidia/Qwen3.6-35B-A3B-NVFP4 \
  --trust-remote-code \
  --tensor-parallel-size 1 --max-model-len 8192 \
  --gpu-memory-utilization 0.92 --max-num-batched-tokens 16384 \
  --limit-mm-per-prompt '{"image":0,"video":0}' \
  --reasoning-parser qwen3 \
  --no-enable-prefix-caching
sudo docker logs --tail 60 pro6000-qwen36
```

Wait for the server's ready message. The captured startup took about 180 to 190 seconds (measured with a 10-second poll) with weights and the image already downloaded. This is not a promise of total setup time. A name conflict means a container of that name already exists; inspect it before stopping or replacing anything.

For long prompts, the same command with `--max-model-len 131072` also served on this card in a separate test; vLLM then reported room for about 23 concurrent full-length requests. Prefix caching was disabled for measurement; enabling it can help real workloads that repeat a long system prompt, but those numbers were not measured here.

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
    'model': 'nvidia/Qwen3.6-35B-A3B-NVFP4',
    'messages': [{'role': 'user', 'content': 'Write a Python function that returns the larger of two integers.'}],
    'max_tokens': 1024,
    'temperature': 0,
    # Thinking is on by default. Turn it off for short, direct answers.
    'chat_template_kwargs': {'enable_thinking': False},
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

With thinking on, reasoning tokens consume the output budget; give `max_tokens` room (the captured arithmetic request used 1,721 tokens). A response ending with `length` may exhaust its budget before producing a useful final answer; inspect it rather than treating a successful HTTP response as a quality pass. The localhost binding plus SSH tunnel keeps the unauthenticated endpoint off the public network.

## Reproduce the measured runs

Use [remote_pro4500_nvfp4.sh](../scripts/qwen3.6-35b-a3b/remote_pro4500_nvfp4.sh) with `SKU=gpu_1x_pro_6000_blackwell` and the exact revision. The runner starts its own server named `vllm-bench` on port 8000. Use an otherwise idle disposable benchmark VM; do not run it beside another service on that port. Preserve its logs and native JSON before removing the VM. It may retry at a lower context limit if startup fails; record the actual value in `max-model-len.txt` and do not label such a retry as the original 8,192-token capture.

The [replay and long-context runner](../scripts/qwen3.6-35b-a3b/remote_pro4500_verify.sh) is a separate experiment. Its 131,072 configured limit does not mean the reported throughput table used 131K prompts: that table used 128-token prompts and an 8,192 context limit. The longest retained prompt test was 120,000 input tokens.

Stop the instance through the marketplace when you are finished; stopping a container alone does not stop VM billing. Review the current price and applicable confirmation before launching or terminating a VM.
