# Muse Glimmer 1.5 30B GPU Benchmark

### Last Edit Date:
MC - 2026.12.21

## Purpose

Muse Glimmer 1.5 is Meta's 30B dense model for agent and coding work (Apache-2.0, with a separate usage policy in the model repo). This page measures sustained text output throughput in vLLM for two of Meta's own checkpoints: the 4-bit NVFP4 weights and the full BF16 weights. It starts with the smallest card tested, then shows what more hardware buys.

The earlier model has its own page: [Muse Glimmer 30B](../muse-glimmer-30b/muse-glimmer-30b.md).

## What fits

| Checkpoint | Weights in GPU memory, as vLLM reported | Smallest card tested |
|---|---:|---|
| `Muse-Glimmer-1.5-30B-NVFP4` | 15.06 GiB | 1× RTX PRO 4500 Blackwell (32 GB) |
| `Muse-Glimmer-1.5-30B` (BF16) | 52.3 GiB | 1× A100 (80 GB) |

The server ran text-only, with image and video inputs disabled. Less expensive cards were not tested, so this page does not claim the lowest possible price. For NVFP4 that includes the 48 GB A6000 at $0.57/hr, which predates Blackwell's native NVFP4 support. A single 48 GB card cannot hold the BF16 weights; two A6000s ($1.14/hr) might, and were not tested either.

## Technique

Random prompts, 128 tokens in and 128 out, request rate inf, end-of-sequence ignored so every request produced exactly 128 tokens. Concurrency 1, 8, 16, 32 and 64, with 5 requests per concurrency slot (160 requests at concurrency 32). The headline is **output token throughput at concurrency 32**, not the peak figure in the same log.

Engine: a **vLLM nightly**, `0.36.0rc1.dev481+g5abeebdb5`, pinned by digest in the footer. Muse Glimmer 1.5 support was merged into vLLM on the capture date, and the latest stable release at that time (0.35.0) predates it.

Serve flags on every row: `--max-model-len 8192`, `--gpu-memory-utilization 0.92`, `--max-num-batched-tokens 16384`, `--kv-cache-dtype fp8`, `--no-enable-prefix-caching`, `--limit-mm-per-prompt '{"image":0,"video":0}'`.

- **Prefix caching was off.** vLLM turns it on by default, and this bench repeats prompts between concurrency levels, so leaving it on inflates the results.
- **Speculative decoding was off.** Meta publishes a DFlash-2 drafter for this model, but random prompts say nothing useful about how often its guesses would be accepted.
- **Sampling:** the client sent no settings, so the server used the model's defaults (temperature 1.0, top_p 0.95, top_k 64).
- Before timing, each server was sent a plain chat question. The script does not judge the reply; we read all four and they were sensible. The raw replies are in `smoke.json` next to each result, and most include reasoning text because no reasoning parser was enabled.

## Results

Captured 2026-12-21.

| Tier | Weights | SKU | $/hr | Output tok/s (c32) | TTFT med (ms) | tok/s per $ | $/1M out tokens |
|---|---|---|---:|---:|---:|---:|---:|
| Smallest tested | NVFP4 | `gpu_1x_pro_4500_blackwell` | 0.92 | 1100.9 | 701.5 | 1196.6 | 0.232 |
| Medium | BF16 | `gpu_1x_a100` | 1.39 | 648.2 | 818.3 | 466.3 | 0.596 |
| Large | BF16 | `gpu_1x_pro_6000_blackwell` | 2.19 | 712.5 | 629.1 | 325.3 | 0.854 |
| Large | NVFP4 | `gpu_1x_pro_6000_blackwell` | 2.19 | 2078.5 | 227.2 | 949.1 | 0.293 |

Output tok/s at every concurrency:

| Weights | SKU | c1 | c8 | c16 | c32 | c64 |
|---|---|---:|---:|---:|---:|---:|
| NVFP4 | `gpu_1x_pro_4500_blackwell` | 43.9 | 333.4 | 627.5 | 1100.9 | 1693.8 |
| BF16 | `gpu_1x_a100` | 26.7 | 201.6 | 378.2 | 648.2 | 1046.0 |
| BF16 | `gpu_1x_pro_6000_blackwell` | 26.5 | 204.0 | 391.4 | 712.5 | 1284.6 |
| NVFP4 | `gpu_1x_pro_6000_blackwell` | 75.7 | 585.6 | 1131.4 | 2078.5 | 3501.9 |

tok/s per $ is the c32 rate divided by $/hr. $/1M out tokens is `$/hr × 1,000,000 / (tok/s × 3600)`. It assumes the card stays this busy for the whole hour.

NVFP4 and BF16 are different weights. Compare speed across them only as a choice between two checkpoints, not as a GPU comparison.

### What more hardware buys

- **NVFP4, PRO 4500 to PRO 6000:** 1.9× the output tokens and about a third of the wait for the first token, at 2.4× the hourly price. Each token costs about 26% more.
- **BF16, A100 to PRO 6000:** about 10% more output tokens at concurrency 32, and each token costs about 43% more. At concurrency 64 the gap was about 23%, and the extra cost per token about 28%.
- **Same PRO 6000, BF16 to NVFP4:** 2.9× the output tokens. Meta's model card reports a 1.3% average accuracy loss for its NVFP4 scheme. These runs used an FP8 KV cache, which differs from that scheme, and quality was not measured.

### Screenshots

**gpu_1x_pro_4500_blackwell** — $0.92/hr — NVFP4 — 1100.9 output tok/s @ c32:

![gpu_1x_pro_4500_blackwell NVFP4 vllm](./images/1xPRO4500-vllm-nvfp4-showcase.png)

**gpu_1x_a100** — $1.39/hr — BF16 — 648.2 output tok/s @ c32:

![gpu_1x_a100 BF16 vllm](./images/1xA100-vllm-bf16-showcase.png)

**gpu_1x_pro_6000_blackwell** — $2.19/hr — BF16 — 712.5 output tok/s @ c32:

![gpu_1x_pro_6000_blackwell BF16 vllm](./images/1xBlackwell-vllm-bf16-showcase.png)

**gpu_1x_pro_6000_blackwell** — $2.19/hr — NVFP4 — 2078.5 output tok/s @ c32:

![gpu_1x_pro_6000_blackwell NVFP4 vllm](./images/1xBlackwell-vllm-nvfp4-showcase.png)

## Notes

- Each concurrency level is one short pass (about 8 to 39 seconds), not an average of repeats. Treat small gaps as noise.
- Because support is this new, a later vLLM build may be faster or slower. These numbers belong to the pinned build.
- Raw JSON, logs and live `nvidia-smi` samples are in `results/raw/muse-glimmer-1.5-30b/`.
- To rerun: on a machine with Docker and the NVIDIA container toolkit, copy `scripts/muse-glimmer-1.5/run_bench.sh` over and run `bash run_bench.sh gpu_1x_pro_4500_blackwell nvfp4` (or another SKU label, with `bf16` or `nvfp4`). The SKU only names the output folder. After these runs the script was changed to listen on localhost only, clean up its container on failure, and stop if any request fails. The serve and benchmark settings are the same.

## Conclusion

For Muse Glimmer 1.5, the NVFP4 weights on one RTX PRO 4500 Blackwell gave the most output tokens per dollar of the four setups in this 128-in, 128-out test. Choose the PRO 6000 with NVFP4 when speed or first-token wait matters more. If you need the full BF16 weights, the A100 cost less per token than the PRO 6000.

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Models:** `meta-models/Muse-Glimmer-1.5-30B-NVFP4` · **Revision:** `10be8b0abc62ea899ac715f7d9ad29517b203604`; `meta-models/Muse-Glimmer-1.5-30B` · **Revision:** `4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa`

**Weights / quantization:** NVFP4 (4-bit) or BF16, as labeled per row · **KV cache:** FP8 on every row.

**Engine:** vLLM `0.36.0rc1.dev481+g5abeebdb5` (`vllm/vllm-openai@sha256:f0c97be473128998c07e70b85dc8afb30dd36654637087d7900a3d96908faabf`).

**Tested workload:** 128 input + 128 output tokens; concurrency 1, 8, 16, 32, and 64. **Configured context limit:** 8,192 tokens. A configured limit is not a benchmark at that length.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-12-21) | List rate checked 2026-12-21 |
|---|---|---|---:|---:|
| 1 × NVIDIA RTX PRO 4500 Blackwell | `gpu_1x_pro_4500_blackwell` | 32 / 32 GB | $0.92/hour | $0.92/hour |
| 1 × NVIDIA A100 | `gpu_1x_a100` | 80 / 80 GB | $1.39/hour | $1.39/hour |
| 1 × NVIDIA RTX PRO 6000 Blackwell | `gpu_1x_pro_6000_blackwell` | 96 / 96 GB | $2.19/hour | $2.19/hour |

Prices are USD for the whole configuration. Benchmark cost calculations use the capture rate. The list rate is a dated quote, not a live price or a reservation; confirm current price and capacity in the marketplace.

**Manual setup required:** no verified one-click recipe reproduces these checkpoints on this engine build. Select a SKU above and configure the workload from Technique.

**[Open Massed Compute — choose a Muse Glimmer 1.5 benchmark GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=muse-glimmer-1.5-30b-footer)**

If the exact configuration is unavailable, check again later or choose another configuration manually. Results above do not establish performance on a different GPU or recipe. Review the applicable billing confirmation before launching; opening this link does not launch a VM.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=muse-glimmer-1.5-30b-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
