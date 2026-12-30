# Arete 27B GPU Benchmark

### Last Edit Date:
MC - 2026.12.04

## Purpose
Arete-27B is Nous Research's supervised fine-tune of Qwen3.8-27B (Apache-2.0, same 27B size, no architecture change). This page measures sustained vLLM output throughput on the exact BF16 weights, then what a more expensive card buys.

## What fits
BF16 weights are about 51 GB on the GPU before the cache. A 48 GB card does not hold them. On 9 Nov 2026 the cheaper in-stock cards (A6000 at $0.57/hr, RTX 6000 Ada at $0.79/hr, L40 at $0.86/hr, L40S at $0.97/hr) were left untested for that reason. The L40S list rate rose to $0.97 on 2026-09-08. Pages that still say $0.88 were captured at the earlier rate. The least expensive live card that ran the model was the 1× A100 at **$1.38/hr**.

## Technique
Random prompts, 128 in, 128 out, request-rate inf. Concurrency 1, 8, 16, 32, and 64. The headline is **output token throughput at concurrency 32**, not the peak figure in the same log.
Engine: **vLLM** `vllm/vllm-openai:v0.27.1` with `--max-model-len 8192`, `--gpu-memory-utilization 0.92`, `--max-num-batched-tokens 16384`, `--kv-cache-dtype fp8`, `--limit-mm-per-prompt '{"image":0}'`, `--reasoning-parser qwen3`. Prefix caching was off.
The A100 kept the server default `max_num_seqs`. Blackwell and the H100 crashed at that default (594 and 333 Mamba cache blocks) and the rows below used `--max-num-seqs 64`. Thirty-two is under 64, so c32 is still a full 32-way run. It is not the same flag as the published Qwen3.8-27B Blackwell row, which left `max_num_seqs` at the default. Read the Blackwell and H100 lines as indicative next to that page.

## Results

| Tier | SKU | $/hr | Output tok/s (c32) | TTFT med (ms) | tok/s per $ | $/1M out tokens |
|---|---|---:|---:|---:|---:|---:|
| Smallest fit | `gpu_1x_DGX_A100` | 1.38 | 613.3 | 961.0 | 444.4 | 0.625 |
| Medium | `gpu_1x_pro_6000_blackwell` | 2.19 | 625.8 | 659.6 | 285.7 | 0.972 |
| Large | `gpu_1x_h100` | 2.73 | 754.1 | 568.4 | 276.2 | 1.006 |

Rates are the live list price on the capture date. One decimal is half-up from the bench text: H100 c32 is 754.05, Blackwell median TTFT is 659.55. tok/s per $ is that c32 rate divided by $/hr. $/1M out tokens is `$/hr × 1,000,000 / (tok/s × 3600)`, using the one-decimal rate. The showcase PNGs keep the unrounded bench figures.

### What more hardware buys
The A100 is the number most people want: **613.3 tok/s** and **444.4 tok/s per dollar**.

Blackwell at $2.19/hr adds about **2%** more output tokens (625.8) and cuts median time-to-first-token from 961 ms to 659.6 ms. Each token costs more. It is not the value pick.

The H100 at $2.73/hr is **1.2×** the A100 on output tokens (754.1) and the lowest first-token wait (568 ms). It is the speed pick, and the worst of the three on tok/s per dollar.

### Screenshots

**gpu_1x_DGX_A100** — $1.38/hr — smallest fit

vllm — 613.3 output tok/s @ c32:
![gpu_1x_DGX_A100 vllm](./images/1xA100-vllm-showcase.png)

**gpu_1x_pro_6000_blackwell** — $2.19/hr — medium

vllm — 625.8 output tok/s @ c32:
![gpu_1x_pro_6000_blackwell vllm](./images/1xBlackwell-vllm-showcase.png)

**gpu_1x_h100** — $2.73/hr — large

vllm — 754.1 output tok/s @ c32:
![gpu_1x_h100 vllm](./images/1xH100-vllm-showcase.png)

## Notes
- Server banner on this harness is vLLM 0.27.1. The retained `vllm-serve.log` on each GPU records image digest `sha256:0a51ea5b4ae2dc5d81890e5173f54203d2a3ae0cfffe51b8fd2afd4391bfd967`.
- Live `nvidia-smi` for the A100 sits next to the successful capture. The successful H100 and Blackwell directories do not. The only samples for those two cards are in the earlier directories whose summaries have empty results, taken while a server was up and before the retry that produced the numbers above.

## Conclusion
Rent the A100 unless first-token wait is the constraint. The H100 is the faster card. Blackwell sits between them on speed and does not win on cost.

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `NousResearch/Arete-27B` · **Revision:** not recorded in the retained capture.

**Weights:** BF16, no weight quantization · **KV cache:** FP8.

**Engine:** vLLM `0.27.1` (`vllm/vllm-openai:v0.27.1@sha256:0a51ea5b4ae2dc5d81890e5173f54203d2a3ae0cfffe51b8fd2afd4391bfd967`, recorded in the retained `vllm-serve.log` on all three GPUs).

**Tested workload:** 128 input + 128 output tokens; concurrency 1, 8, 16, 32, and 64. **Configured context limit:** 8,192 tokens; this was not an 8,192-token workload test. See Technique for the GPU-specific sequence limits.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-11-09) | List rate checked 2026-12-04 |
|---|---|---|---:|---:|
| 1 × NVIDIA DGX A100 | `gpu_1x_DGX_A100` | 80 / 80 GB | $1.38/hour | $1.42/hour |
| 1 × NVIDIA RTX PRO 6000 Blackwell | `gpu_1x_pro_6000_blackwell` | 96 / 96 GB | $2.19/hour | $2.19/hour |
| 1 × NVIDIA H100 | `gpu_1x_h100` | 80 / 80 GB | $2.73/hour | $3.10/hour |

Prices are USD for the whole configuration. Results and cost comparisons above use the capture-date rates. The newer rates are dated quotes from Massed Compute inventory, not live prices or reservations; `gpu_1x_h100` was unavailable when checked 2026-12-04 — check again later. Confirm price and capacity before launch.

**Manual setup required:** no verified one-click recipe reproduces this exact checkpoint and engine configuration. The model revision was not retained, so an exact reproduction cannot yet be promised; the engine image is pinned by digest above. Select a SKU above and configure the workload from Technique; the link below does not preselect a GPU or install Arete.

**[Open Massed Compute — choose an Arete benchmark GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=arete-27b-footer)**

If the exact configuration is unavailable, check again later or choose another configuration manually. The results above do not establish performance on a different GPU or recipe. Review the applicable billing confirmation before launching; opening this link does not launch a VM.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=arete-27b-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
