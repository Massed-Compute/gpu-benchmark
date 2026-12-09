Arete-27B benchmark: sustained vLLM output throughput on A100, RTX PRO 6000 Blackwell, and H100.

Full benchmark: https://github.com/Massed-Compute/gpu-benchmark/blob/main/arete-27b/arete-27b.md
Model: NousResearch/Arete-27B. Immutable revision not recorded in the retained capture.
Weights: BF16, no weight quantization. KV cache: FP8.
Engine: vLLM 0.27.1, vllm/vllm-openai:v0.27.1@sha256:0a51ea5b4ae2dc5d81890e5173f54203d2a3ae0cfffe51b8fd2afd4391bfd967.
Tested workload: 128 input + 128 output tokens; concurrency 1, 8, 16, 32, 64. Configured context limit: 8,192 tokens, not a benchmark at that length.

Whole-configuration USD/hour — capture 2026-11-09 / list price checked 2026-12-04:
- 1 × DGX A100, gpu_1x_DGX_A100, 80 GB each / 80 GB total: $1.38 / $1.42.
- 1 × RTX PRO 6000 Blackwell, gpu_1x_pro_6000_blackwell, 96 GB each / 96 GB total: $2.19 / $2.19.
- 1 × H100, gpu_1x_h100, 80 GB each / 80 GB total: $2.73 / $3.10 (unavailable when checked 2026-12-04; check again later).

Manual setup required. No verified one-click recipe reproduces this exact model and engine configuration; the missing checkpoint revision prevents an exact-reproduction promise. This link does not preselect a GPU or install Arete.
Open Massed Compute — choose an Arete benchmark GPU manually:
https://massedcompute.com/?utm_source=youtube.com&utm_campaign=gpu-benchmark&utm_content=arete-27b-video

Confirm current price and capacity. If unavailable, check again later or select another configuration manually; the benchmark does not establish performance on a different GPU or recipe. Review applicable billing confirmation before launching. Opening the link does not launch a VM.
