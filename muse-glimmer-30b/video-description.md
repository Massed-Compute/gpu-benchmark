Muse Glimmer 30B benchmark: RTX PRO 4500 Blackwell configurations and an L40S comparison.

Full benchmark: https://github.com/Massed-Compute/gpu-benchmark/blob/main/muse-glimmer-30b/muse-glimmer-30b.md
Immutable model revisions were not recorded in the retained captures. These are distinct workloads:
- Meta GGUF: meta-models/Muse-Glimmer-30B-GGUF, muse-glimmer-30B-kquant-dynamic.gguf, Q4_K Medium; llama.cpp CUDA, exact tip SHA not retained (depth-1 clone on 2026-08-11; minimum required merge commit 62bf73d25c53b8161f8a22894d4f90c4aebbd7d0, PR #26841). pp128 prefill and tg128 decode, 5 repetitions, single stream.
- Community NVFP4: Inferact/Muse-Glimmer-30B-NVFP4-W4A4, W4A4 weights, FP8 KV; vllm/vllm-openai:muse-glimmer, immutable image digest not retained. 128 input + 128 output tokens, concurrency 1, 8, 32.
- Meta BF16: meta-models/Muse-Glimmer-30B, BF16 weights, FP8 KV; same vLLM image tag. 128 input + 128 output tokens, c32 headline, 4 GPUs.
The model's advertised 131K context is not the tested workload length.

Whole-configuration USD/hour — capture 2026-08-11 / list price checked 2026-12-04:
- 1 × RTX PRO 4500 Blackwell, gpu_1x_pro_4500_blackwell, 32 GB each / 32 GB total, GGUF or NVFP4: $0.76 / $0.92.
- 2 × RTX PRO 4500 Blackwell, gpu_2x_pro_4500_blackwell, 32 GB each / 64 GB total, GGUF: $1.52 / $1.84.
- 4 × RTX PRO 4500 Blackwell, gpu_4x_pro_4500_blackwell, 32 GB each / 128 GB total, GGUF or BF16: $3.04 / $3.68.
- 8 × RTX PRO 4500 Blackwell, gpu_8x_pro_4500_blackwell, 32 GB each / 256 GB total, GGUF: $6.08 / $7.36.
- 1 × L40S, gpu_1x_l40s, 48 GB each / 48 GB total, GGUF: $0.88 / $0.97.
Benchmark cost comparisons use capture rates. The L40S rate rose from $0.88 to $0.97/hour on 2026-09-08. All five SKUs above were unavailable when checked 2026-12-04; check again later.

Manual setup required. No verified one-click recipe reproduces these model and engine combinations; missing immutable revisions prevent an exact-reproduction promise. This link does not preselect a GPU or install Muse.
Open Massed Compute — choose a Muse benchmark GPU manually:
https://massedcompute.com/?utm_source=youtube.com&utm_campaign=gpu-benchmark&utm_content=muse-glimmer-30b-video

Confirm current price and capacity. If unavailable, check again later or select another configuration manually; the benchmark does not establish performance on a different GPU or recipe. Review applicable billing confirmation before launching. Opening the link does not launch a VM.
