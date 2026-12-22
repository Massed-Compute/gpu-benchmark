Qwen3.6-35B-A3B NVFP4 benchmark: one RTX PRO 6000 Blackwell reached 2,439.1 output tokens/s and one RTX PRO 4500 Blackwell 1,344.5, both at 32 concurrent requests (aggregate, short synthetic runs).

Full benchmark: https://github.com/Massed-Compute/gpu-benchmark/blob/main/qwen3.6-35b-a3b/pro-6000-nvfp4.md
Model: nvidia/Qwen3.6-35B-A3B-NVFP4; revision: 1355db6a052410cfd62085d94b58866fd0f2c3c5
Weights: NVFP4 experts and lm_head, FP8 attention (ModelOpt). KV cache: vLLM default (auto).
Engine: vLLM 0.34.0, vllm/vllm-openai:v0.34.0@sha256:20fdb089454afbb324efa4110a2c025ff7b27cc1a086e07aa580b18df8ad1ce1
Tested workload: 128 input + 128 output tokens; concurrency 1, 8, 32. Configured context limit: 8,192 tokens; not a test at that length. A separate 131,072-token server was tested with 32K and 120K prompts.

Whole-configuration USD/hour, at capture / list price checked 2026-12-22:
- 1 × RTX PRO 4500 Blackwell, gpu_1x_pro_4500_blackwell, 32 GB each / 32 GB total: $0.92 (2026-12-07) / $0.92.
- 1 × RTX PRO 6000 Blackwell, gpu_1x_pro_6000_blackwell, 96 GB each / 96 GB total: $2.19 (2026-12-22) / $2.19.

The chat answers in the video were recorded on the RTX PRO 6000 and play at recorded speed. The server start is shortened.

Manual setup required. This link does not preselect a GPU or install the model.
Open Massed Compute — choose a GPU manually:
https://massedcompute.com/?utm_source=youtube.com&utm_campaign=gpu-benchmark&utm_content=qwen3.6-35b-a3b-nvfp4-video

Confirm current price and capacity. If unavailable, check again later or select another configuration manually; the benchmark does not establish performance on a different GPU or recipe. Review applicable billing confirmation before launching. Opening the link does not launch a VM.
