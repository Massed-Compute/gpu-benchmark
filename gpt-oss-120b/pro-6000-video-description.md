# gpt-oss-120b on one PRO 6000: speed, cost, and what the numbers mean

One RTX PRO 6000 Blackwell 96 GB, official gpt-oss-120b MXFP4 weights, and repeated measurements. We walk through aggregate throughput, per-request waiting time, a separate long-context test, and the pinned setup.

Primary capture: December 2, 2026. Three measured repeats after warmup at each concurrency. c32 mean output throughput: 1,450.7 tokens/second across concurrent requests. Zero reported failures in nine primary runs. These are short synthetic measurements, not a production reliability guarantee or an answer-quality evaluation.

Exact configuration:
- GPU: 1 × RTX PRO 6000 Blackwell, 96 GB per GPU / 96 GB total
- SKU: gpu_1x_pro_6000_blackwell
- Model: openai/gpt-oss-120b
- Revision: b5c939de8f754692c1647ca79fbf85e8c1e70f8a
- Weights: MXFP4; KV cache: bfloat16
- Engine: vLLM 0.32.0; pinned image digest and flags in the report
- Throughput workload: 128 input + 128 output tokens, concurrency 1/8/32, context limit 8,192
- Separate long-context experiment: 131,072 configured limit; measured prompts up to 120,000 input + 256 output tokens
- Capture rate Dec. 2 and list rate rechecked Dec. 3, 2026: $2.19/hour

At the measured c32 rate: $0.419 per million output tokens in compute time. Actual VM bills include downloading, startup and idle time; visible answer length can differ from billed/generated reasoning tokens. Confirm current price and stock before launch.

Manual setup is required. Open Massed Compute, sign in, select the exact GPU and an Ubuntu image with NVIDIA drivers, review billing, then follow the pinned instructions. This homepage link does not preselect the GPU or install the model:

https://massedcompute.com/?utm_source=youtube.com&utm_campaign=gpu-benchmark&utm_content=gpt-oss-120b-pro-6000-blackwell-video

Repository: https://github.com/Massed-Compute/gpu-benchmark

Editorial note: after the report and recipe are published, replace this editorial note with their verified public permalinks. Do not publish a guessed branch or guide URL.

Be efficient. Find the right GPU for your workload at massedcompute.com.
