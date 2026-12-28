# Qwen4 35B-A3B GPU Benchmark

### Last Edit Date:
MC - 2026.12.16

## Purpose
Qwen4-35B-A3B is Qwen's December 2026 mixture-of-experts model (Apache-2.0): about 35B total parameters with 8 of 256 experts active per token, a hybrid of 30 linear-attention and 10 full-attention layers, and a built-in vision tower. This page measures sustained vLLM output throughput on the exact BF16 weights, from the least expensive setup that holds them up to two H100s. It uses the same bench profile as the [Qwen3.6-35B-A3B page](../qwen3.6-35b-a3b/qwen3.6-35b-a3b.md).

## What fits
The BF16 checkpoint is 113.6 GB on disk. The vLLM recipe puts the GPU-resident BF16 weights at about 72.7 GB, with one large embedding table kept in host RAM. That rules out any single 48 GB card. A single 80 GB card (A100 or H100) would leave little room for the KV cache, so it was not tested. The 1× H200 had no capacity on 16 Dec 2026.

The least expensive configuration that ran the model was **2× L40S at $1.94/hr**, with the model split across both cards. A 2× A6000 low-RAM box ($1.10/hr, 96 GB VRAM total) was in stock but left untested: its 48 GiB of host RAM is close to the ~41 GB of host memory the recipe asks for with BF16.

## Technique
Random prompts, 128 in, 128 out requested, request-rate inf. The bench tool re-aligned the prompts to Qwen4's tokenizer, so they averaged about 122 input tokens (19,584 over 160 requests at c32); output stayed at 128. Concurrency 1, 8, 16, 32, and 64. The headline is **output token throughput at concurrency 32**, not the peak figure in the same log.
Engine: **vLLM** dev build `0.1.dev26393+gf247de72b` from `vllm/vllm-openai:qwen4` (Qwen4 needs vLLM 0.36 or later, not yet released as of 16 Dec 2026; this is a pre-release dev build, not an official release), pinned by digest in the footer. Serve flags: `--revision c93e56b88723044caa5fb44d752795e41f7a0cc8`, `--max-model-len 8192`, `--gpu-memory-utilization 0.92`, `--max-num-batched-tokens 16384`, `--max-num-seqs 128`, `--kv-cache-dtype fp8`, `--limit-mm-per-prompt '{"image":0,"video":0}'`, `--trust-remote-code`, and `--tensor-parallel-size` equal to the GPU count. `--trust-remote-code` lets the model repo run code, so keep the pinned revision when you reproduce this. Prefix caching was left at the server default, as on earlier pages. Each concurrency level used seed 0 on the same server, so later levels can resend earlier prompts; the cache hit rate was not recorded. With 128-token output, decode dominates the run.
Speculative decoding (Qwen4's MTP head) was **off**. Random prompts make draft acceptance meaningless, and the Qwen3.6 page ran without it. The vLLM recipe's NVFP4 KV cache was not used because Hopper and Ada cards do not support it; FP8 KV ran on all three.

## Results

| Tier | SKU | $/hr | Output tok/s (c32) | TTFT med (ms) | tok/s per $ | $/1M out tokens |
|---|---|---:|---:|---:|---:|---:|
| Smallest fit | `gpu_2x_l40s` | 1.94 | 819.2 | 348.9 | 422.3 | 0.658 |
| Medium | `gpu_1x_pro_6000_blackwell_low_storage` | 2.19 | 1012.3 | 181.2 | 462.2 | 0.601 |
| Large | `gpu_2x_h100` | 6.20 | 1417.8 | 274.1 | 228.7 | 1.215 |

Rates are the live list price on the capture date. One decimal is half-up from the bench text: Blackwell c32 is 1012.25, H100 c32 is 1417.83. tok/s per $ is that c32 rate divided by $/hr. $/1M out tokens is `$/hr × 1,000,000 / (tok/s × 3600)`, using the one-decimal rate. All 160 requests at c32 succeeded on every configuration. The showcase PNGs keep the unrounded bench figures.

### What more hardware buys
The 2× L40S is the least expensive way in: **819.2 tok/s** at $1.94/hr. It gets crowded past 32 users. At concurrency 64 it adds only about 9% more output (895.1 tok/s) while the median first-token wait jumps from 349 ms to 5.3 s, which points to requests waiting for cache space on the two 48 GB cards.

One RTX PRO 6000 at $2.19/hr is **1.2×** the L40S pair on output tokens (1012.3), halves the first-token wait (181 ms), and is the best value of the three at **462.2 tok/s per dollar**. It keeps scaling to 1479.3 tok/s at concurrency 64.

Two H100s at $6.20/hr are **1.4×** the Blackwell card (1417.8 tok/s) and reach 1875.1 tok/s at concurrency 64. That speed costs about twice as much per token.

### Against Qwen3.6-35B-A3B
On the same RTX PRO 6000 GPU (the standard-storage SKU), Qwen3.6-35B-A3B ran 1073.8 tok/s at c32 (captured 2026-07-28). Qwen4 ran 1012.3, about 6% lower, with a lower first-token wait (181 ms against 206 ms). The vLLM build, the multimodal limit flag, and the input length (about 122 tokens here, 128 on the Qwen3.6 run) differ between the two runs, so read this as indicative, not a strict A/B.

### Screenshots

**gpu_2x_l40s** — $1.94/hr — smallest fit

vllm — 819.2 output tok/s @ c32:
![gpu_2x_l40s vllm](./images/2xL40S-vllm-showcase.png)

**gpu_1x_pro_6000_blackwell_low_storage** — $2.19/hr — medium

vllm — 1012.3 output tok/s @ c32:
![gpu_1x_pro_6000_blackwell_low_storage vllm](./images/1xBlackwell-vllm-showcase.png)

**gpu_2x_h100** — $6.20/hr — large

vllm — 1417.8 output tok/s @ c32:
![gpu_2x_h100 vllm](./images/2xH100-vllm-showcase.png)

## Notes
- Raw bench text, live `nvidia-smi`, serve logs, and `DONE` for each GPU are under `results/raw/qwen4-35b-a3b/`. `run-config.json` there records the model revision, image digest, and every serve and bench flag; the serve logs show the image digest but do not echo the arguments.
- Checkpoint size and memory figures come from the Hugging Face repo at the pinned revision and the vLLM Qwen4 recipe. Stock, host RAM, and prices come from Massed Compute inventory on 16 Dec 2026.
- The Blackwell box was the reduced-storage variant (350 GB disk, same GPU and price as `gpu_1x_pro_6000_blackwell`). The 113.6 GB checkpoint and the engine image fit.
- The first L40S attempt stopped during setup, before any benchmark ran. The rerun on the same VM produced the numbers above.

## Conclusion
Rent the single RTX PRO 6000. It is faster than the 2× L40S, costs only $0.25/hr more, and gives the most tokens per dollar. Take the 2× L40S only if the lowest hourly rate matters most and you stay at or below about 32 concurrent users. Take 2× H100 when raw speed matters more than cost.

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `Qwen/Qwen4-35B-A3B` · **Revision:** `c93e56b88723044caa5fb44d752795e41f7a0cc8`.

**Weights:** BF16, no weight quantization · **KV cache:** FP8.

**Engine:** vLLM `0.1.dev26393+gf247de72b` (`vllm/vllm-openai:qwen4@sha256:63a160daa7b2c7eac713d2097c6d84d52d4ccf9a935788acdd610a563d39d286`, the same digest on all three GPUs). Pull by digest: the `:qwen4` tag is a pre-release build and can move.

**Tested workload:** 128 input tokens requested (about 122 after the tokenizer re-alignment) + 128 output tokens; concurrency 1, 8, 16, 32, and 64. **Configured context limit:** 8,192 tokens; this was not an 8,192-token workload test.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-12-16) | List rate checked 2026-12-16 |
|---|---|---|---:|---:|
| 2 × NVIDIA L40S | `gpu_2x_l40s` | 48 / 96 GB | $1.94/hour | $1.94/hour |
| 1 × NVIDIA RTX PRO 6000 Blackwell | `gpu_1x_pro_6000_blackwell_low_storage` | 96 / 96 GB | $2.19/hour | $2.19/hour |
| 2 × NVIDIA H100 PCIe | `gpu_2x_h100` | 80 / 160 GB | $6.20/hour | $6.20/hour |

Prices are USD for the whole configuration. Results and cost comparisons above use the capture-date rates. These are dated quotes from Massed Compute inventory, not live prices or reservations. Confirm price and capacity before launch.

**Manual setup required:** no verified one-click recipe reproduces this exact checkpoint and engine configuration. Select a SKU above and configure the workload from Technique; the link below does not preselect a GPU or install Qwen4.

**[Open Massed Compute — choose a Qwen4 benchmark GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=qwen4-35b-a3b-footer)**

If the exact configuration is unavailable, check again later or choose another configuration manually. The results above do not establish performance on a different GPU or recipe. Review the applicable billing confirmation before launching; opening this link does not launch a VM.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=qwen4-35b-a3b-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
