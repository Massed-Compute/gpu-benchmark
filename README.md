# GPU Benchmark

This repository contains GPU benchmarks for large language model inference and fine-tuning.

![Datacenter](./shared-images/datacenter.jpg)

## About Massed Compute

Massed Compute offers scalable GPU cloud for AI research, VFX, data science, and more.


## Benchmarking Overview

Browse measured throughput, latency, memory use and cost by model and GPU configuration.

### Newest

- [Qwen3-235B-A22B BF16 inference (8× A100 SXM4)](./a100-sxm4/a100-sxm4.md)
- [DeepSeek-R1-Distill-Llama-70B LoRA training (8× A100 SXM4)](./a100-sxm4/lora-70b.md)
- [Muse Glimmer 1.5 30B (RTX PRO 4500 NVFP4 / A100 BF16 / Blackwell)](./muse-glimmer-1.5-30b/muse-glimmer-1.5-30b.md)
- [gpt-oss-120b (A100)](./gpt-oss-120b/gpt-oss-120b.md)
- [Ornith-1.5-9B (A6000)](./ornith-1.5-9b/ornith-1.5-9b.md)
- [Arete 27B](./arete-27b/arete-27b.md)
- [Qwen3-235B-A22B-FP8 (4× Blackwell)](./qwen3-235b-a22b-fp8/qwen3-235b-a22b-fp8.md)
- [MiniMax-M2.5 FP8 (4× Blackwell)](./minimax-m2.5-fp8/minimax-m2.5-fp8.md)
- [MiniCPM-V-4.7-35B-A3B (Blackwell)](./minicpm-v-4.7-35b-a3b/minicpm-v-4.7-35b-a3b.md)
- [LFM2.5-24B-A2B (L40S FP8 / A100 BF16 / Blackwell BF16)](./lfm2.5-24b-a2b/lfm2.5-24b-a2b.md)
- [Kolibri-1 FP8 (Blackwell / 2× A100 / H200)](./kolibri-1/kolibri-1.md)
- [Clef (A100 / Blackwell)](./clef/clef.md)
- [JEV-27B-VL (A100 / H100 / Blackwell)](./jev-27b-vl/jev-27b-vl.md)
- [Xing4.0-29B-A4B (A100 / H100 / Blackwell)](./xing4-29b-a4b/xing4-29b-a4b.md)
- [Qwen-Image-2.1 (A6000 / L40S / Blackwell)](./qwen-image-2.1/qwen-image-2.1.md)
- [Laya (A6000 / L40S / Blackwell)](./laya/laya.md)
- [Ternary Bonsai 2 27B GGUF (A6000 / L40S / Blackwell)](./ternary-bonsai-2-27b-gguf/ternary-bonsai-2-27b-gguf.md)
- [Nex-N2.5-mini (A100 / Blackwell)](./nex-n2.5-mini/nex-n2.5-mini.md)
- [MiniCPM5 2B (A6000 / L40S / Blackwell)](./minicpm5-2b/minicpm5-2b.md)
- [DeepSeek V4.1 Flash (8× Blackwell / 8× H100)](./deepseek-v4.1-flash/deepseek-v4.1-flash.md)
- [Spark-X2.5-4B (A6000 / L40S / Blackwell)](./spark-x2.5-4b/spark-x2.5-4b.md)
- [MiniMax-H3 Turbo (A6000 / L40S / Blackwell ComfyUI)](./minimax-h3-turbo/minimax-h3-turbo.md)
- [LTX 2.5 Distilled T2V (L40S / A100 / Blackwell)](./ltx-2.5/ltx-2.5.md)
- [Qwen3.8 27B OBLITERATED (A100 / Blackwell / H100)](./qwen3.8-27b-obliterated/qwen3.8-27b-obliterated.md)
- [GLM 5.3 Flash (4× Blackwell / 8× H100)](./glm-5.3-flash/glm-5.3-flash.md)
- [LFM2.5 VL 3B (A6000 / L40S / Blackwell)](./lfm2.5-vl-3b/lfm2.5-vl-3b.md)
- [Nemotron 3.5 Lightning 30B (L40S / A100 / Blackwell)](./nemotron-3.5-lightning-30b/nemotron-3.5-lightning-30b.md)
- [Qwen3.8 27B (L40S FP8 / A100 BF16 / Blackwell BF16)](./qwen3.8-27b/qwen3.8-27b.md)
- [gpt-oss-20b (L40S / 2×L40S / H200)](./gpt-oss-20b/gpt-oss-20b.md)

### Muse Glimmer

- [Muse Glimmer 30B](./muse-glimmer-30b/muse-glimmer-30b.md)
- [Inkling-Small GGUF (1×/2×/4× Blackwell)](./inkling-small-gguf/inkling-small-gguf.md)
- [DeepSeek-V4-Flash-0731 (4× Blackwell SGLang)](./deepseek-v4-flash-0731/deepseek-v4-flash-0731.md)

### Llama

- [Llama 3 70B](./llama-3/llama-3-70B.md)
- [Llama 3.1 70B](./llama-3/llama-3.1-70B.md)
- [Llama 3.1 8B](./llama-3.1-8b/llama-3.1-8b.md)
- [Llama 3.3 70B](./llama-3.3-70b/llama-3.3-70b.md)

### NVIDIA Nemotron

- [Llama 3.1 Nemotron Nano 8B](./nemotron-nano-8b/nemotron-nano-8b.md)
- [Nemotron 3.5 Lightning 30B](./nemotron-3.5-lightning-30b/nemotron-3.5-lightning-30b.md)
- [Nemotron 3 Nano 30B (A3B)](./nemotron-3-nano-30b/nemotron-3-nano-30b.md)
- [Llama 3.1 Nemotron 70B Instruct](./nemotron-70b-instruct/nemotron-70b-instruct.md)

### DeepSeek

- [DeepSeek-R1-Distill-Llama-70B LoRA training (8× A100 SXM4)](./a100-sxm4/lora-70b.md)
- [DeepSeek V4.1 Flash](./deepseek-v4.1-flash/deepseek-v4.1-flash.md)
- [DeepSeek R1 Distill Llama 8B](./deepseek-r1-distill-llama-8b/deepseek-r1-distill-llama-8b.md)
- [DeepSeek R1 Distill Qwen 32B](./deepseek-r1-distill-qwen-32b/deepseek-r1-distill-qwen-32b.md)
- [DeepSeek R1 Distill Llama 70B](./deepseek-r1-distill-llama-70b/deepseek-r1-distill-llama-70b.md)
- [DeepSeek V4 Flash](./deepseek-v4-flash/deepseek-v4-flash.md)

### Qwen

- [Qwen3-235B-A22B BF16 inference (8× A100 SXM4)](./a100-sxm4/a100-sxm4.md)
- [Qwen3-235B-A22B-FP8 (4× Blackwell)](./qwen3-235b-a22b-fp8/qwen3-235b-a22b-fp8.md)
- [Qwen2.5 7B Instruct](./qwen2-5-7b-instruct/qwen2-5-7b-instruct.md)
- [Qwen3 32B](./qwen3-32b/qwen3-32b.md)
- [Qwen3 30B-A3B (MoE)](./qwen3-30b-a3b/qwen3-30b-a3b.md)
- [Qwen3.6 35B-A3B](./qwen3.6-35b-a3b/qwen3.6-35b-a3b.md)
- [Qwen3.8 27B](./qwen3.8-27b/qwen3.8-27b.md)
- [Qwen3.8 27B OBLITERATED](./qwen3.8-27b-obliterated/qwen3.8-27b-obliterated.md)

### GLM

- [GLM 5.3 Flash](./glm-5.3-flash/glm-5.3-flash.md)
- [GLM-4.7-Flash](./glm-4.7-flash/glm-4.7-flash.md)

### MiniMax

- [MiniMax-M2.5 FP8 (4× Blackwell)](./minimax-m2.5-fp8/minimax-m2.5-fp8.md)

### Spark

- [Spark-X2.5-4B](./spark-x2.5-4b/spark-x2.5-4b.md)

### Ornith

- [Ornith 1.0 9B](./ornith-1.0-9b/ornith-1.0-9b.md)
- [Ornith 1.0 35B (MoE)](./ornith-1.0-35b/ornith-1.0-35b.md)

### MiniCPM-Robot (embodied)

- [MiniCPM-RobotManip](./minicpm-robotmanip/minicpm-robotmanip.md)
- [MiniCPM-RobotTrack](./minicpm-robottrack/minicpm-robottrack.md)

### Image / Video

- [Qwen-Image-2.1 (A6000 / L40S / Blackwell)](./qwen-image-2.1/qwen-image-2.1.md)
- [MiniMax-H3 Turbo](./minimax-h3-turbo/minimax-h3-turbo.md)
- [LTX 2.5 Distilled T2V (L40S / A100 / Blackwell)](./ltx-2.5/ltx-2.5.md)
- [MiniMax H3 (FL2VA / ComfyUI Ref2VA / Atlántida)](./minimax-h3/minimax-h3.md)
- [Krea 2 Turbo](./krea-2-turbo/krea-2-turbo.md)
- [Bernini-R 14B](./bernini-r-14b/bernini-r-14b.md)

### Image / Multimodal

- [LFM2.5 VL 3B](./lfm2.5-vl-3b/lfm2.5-vl-3b.md)
- [Ideogram v4 Instant](./ideogram-v4-instant/ideogram-v4-instant.md)
- [SenseNova-U1 Infographic V3](./sensenova-u1-8b-mot-infographic-v3/sensenova-u1-8b-mot-infographic-v3.md)

### Classification / decisions

- [Laya](./laya/laya.md)

### Creative writing

- [Astrea R8 Chat 9B](./astrea-r8-chat-9b/astrea-r8-chat-9b.md)

### Hunyuan / Hy3

- [Hy3 IQ1_M GGUF](./hy3-iq1-m/hy3-iq1-m.md)

### Motif

- [Motif-3-Beta (partial)](./motif-3-beta/motif-3-beta.md)

### Llama.cpp / GGUF

- [Ternary Bonsai 2 27B GGUF](./ternary-bonsai-2-27b-gguf/ternary-bonsai-2-27b-gguf.md)
- [Bonsai 27B Q1_0](./bonsai-27b-q1-0/bonsai-27b-q1-0.md)

### Vision-Language

- [Qwen3-VL-4B Heretic](./qwen3-vl-4b-heretic/qwen3-vl-4b-heretic.md)

### Wave 5 (2026-07-22)

- [Laguna XS.2](./laguna-xs-2/laguna-xs-2.md)
- [Laguna S 2.1](./laguna-s-2.1/laguna-s-2.1.md)
- [Atlas-Coder-2 0.5B](./atlas-coder-2-0.5b/atlas-coder-2-0.5b.md)
- [Nanbeige4.2 3B](./nanbeige4-2-3b/nanbeige4-2-3b.md)
- [Solar Open2 250B-A15B (NVFP4)](./solar-open2-250b-a15b/solar-open2-250b-a15b.md)
- [Mage-Flow](./mage-flow/mage-flow.md)
- [FLUX.1-dev INT8 ConvRot](./flux1-dev-int8-convrot/flux1-dev-int8-convrot.md)

Each benchmark includes:

- **Model Description**: Overview of the model being tested.
- **Hardware Specifications**: Details about the GPUs used.
- **Benchmark Results**: Inference speed and performance metrics.

## Methodology

The original 2024 Llama 3 suite used [Hugging Face TGI](https://github.com/huggingface/text-generation-inference). The 2026 additions use modern serving engines — [vLLM](https://github.com/vllm-project/vllm) and [SGLang](https://github.com/sgl-project/sglang) — run on live Massed Compute instances.

Pinned profile for the 2026 runs: random prompts, input=128 / output=128 tokens, request-rate=inf, concurrency 1 / 8 / 32 (headline numbers use concurrency 32). GPUs include RTX PRO 6000 Blackwell, H100, H200 NVL, and L40S. Bench VMs were terminated after each capture.
The 2026-07-21 wave adds Astrea, Hy3, Ideogram Instant, Motif (partial), Bonsai Q1_0, and Qwen3-VL Heretic, plus a SenseNova showcase refresh. The 2026-07-20 additions also cover agentic coding (Ornith), embodied VLA (MiniCPM-Robot), text-to-image (Krea 2 Turbo), and video rendering (Bernini-R), with modality-appropriate metrics alongside the vLLM/SGLang LLM profile.
The 2026-07-22 Wave 5 adds Laguna XS/S, Atlas-Coder-2, Nanbeige4.2-3B, Solar Open2 NVFP4, Mage-Flow, and FLUX.1-dev INT8 ConvRot. Some pages use transformers or custom chat harnesses rather than `vllm bench serve` — see each page’s Technique section before comparing across models. Reproduction scripts for Wave 5 live under [`scripts/wave5/`](./scripts/wave5/README.md).


---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark">
    <img src="./shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>

<p align="center">
  <strong><a href="https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark">LAUNCH GPU OR CPU INSTANCE</a></strong>
</p>

> **Pricing note:** Listed `$/hr` rates are point-in-time from the capture date. Confirm live pricing in the marketplace before you launch — rates can change. Pay only for the hours you use.
