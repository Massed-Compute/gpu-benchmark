Muse Glimmer 1.5 30B benchmark: sustained vLLM output throughput on RTX PRO 4500 Blackwell, A100, and RTX PRO 6000 Blackwell.

Full benchmark: https://github.com/Massed-Compute/gpu-benchmark/blob/main/muse-glimmer-1.5-30b/muse-glimmer-1.5-30b.md
Models: meta-models/Muse-Glimmer-1.5-30B-NVFP4 at revision 10be8b0abc62ea899ac715f7d9ad29517b203604; meta-models/Muse-Glimmer-1.5-30B (BF16) at revision 4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa.
KV cache: FP8.
Engine: vLLM 0.36.0rc1.dev481+g5abeebdb5, vllm/vllm-openai@sha256:f0c97be473128998c07e70b85dc8afb30dd36654637087d7900a3d96908faabf.
Tested workload: 128 input + 128 output tokens; concurrency 1, 8, 16, 32, 64. Configured context limit: 8,192 tokens, not a benchmark at that length.

Whole-configuration USD/hour, captured and checked 2026-12-21:
- 1 × RTX PRO 4500 Blackwell, gpu_1x_pro_4500_blackwell, 32 GB each / 32 GB total: $0.92.
- 1 × A100, gpu_1x_a100, 80 GB each / 80 GB total: $1.39.
- 1 × RTX PRO 6000 Blackwell, gpu_1x_pro_6000_blackwell, 96 GB each / 96 GB total: $2.19.

Manual setup required. No verified one-click recipe reproduces these checkpoints on this engine build. This link does not preselect a GPU or install Muse Glimmer.
Open Massed Compute — choose a Muse Glimmer 1.5 benchmark GPU manually:
https://massedcompute.com/?utm_source=youtube.com&utm_campaign=gpu-benchmark&utm_content=muse-glimmer-1.5-30b-video

Confirm current price and capacity. If unavailable, check again later or select another configuration manually; the benchmark does not establish performance on a different GPU or recipe. Review applicable billing confirmation before launching. Opening the link does not launch a VM.
