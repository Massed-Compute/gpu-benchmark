# NemoChonk Nano 95B GPU Benchmark

### Last Edit Date:
MC - 2026.12.28

## Purpose
NemoChonk-Nano-95B-A7B-Preview (also called Mistral 5 Nano Preview) is Mistral's December 2026 mixture-of-experts model: 95.2B total parameters with about 6.7B active per token, mixing linear attention with sparse attention, plus a vision encoder. This page measures sustained vLLM output throughput on the published checkpoint, on the single GPUs that can hold it.

## What fits
The checkpoint is 63.3 GB on disk and vLLM loaded about 53 GiB of weights onto the GPU, so it needs a card with more than 48 GB. Memory is not the only limit. vLLM accepts this checkpoint format only on GPUs with compute capability 9.0 or newer, which means Hopper and Blackwell.

- **1× A100 SXM4 80 GB ($1.42/hr): does not run.** We launched it. The weights would fit, but vLLM stopped with `The quantization method mistral5 is not supported for the current GPU. Minimum capability: 90. Current capability: 80.` The log is in the raw folder.
- **RTX A6000, L40, L40S and RTX 6000 Ada: not launched.** Their compute capability is 8.6 or 8.9, below that same minimum, so adding more of these cards does not help.
- **2× RTX PRO 4500 Blackwell 32 GB ($1.84/hr): untested.** It is new enough, but the vLLM recipe reports 31.3 GiB of weights per GPU when the model is split across two, which leaves almost nothing on a 32 GB card.

The least expensive configuration we ran successfully was **1× RTX PRO 6000 Blackwell at $2.19/hr**.

## Technique
Random prompts, 128 tokens in and 128 out, request-rate inf, concurrency 1, 8, 16, 32 and 64, with five prompts per concurrency slot. `--ignore-eos` keeps every response at the full 128 tokens. One warm-up pass was discarded. The headline is **output token throughput at concurrency 32** from the first run at that level; two repeat runs followed.

Engine: **vLLM** `0.36.0rc1.dev929+g5a75d5f1a`, a nightly build pinned by digest in the footer. It is a pre-release, so later versions may perform differently. Serve flags: `--revision 001e8a39c5a0559a4da5683056bcc5547f0a2a18`, `--tokenizer-mode mistral`, `--config-format mistral`, `--tensor-parallel-size 1`, `--max-model-len 8192`, `--gpu-memory-utilization 0.92`, `--max-num-batched-tokens 16384`, `--max-num-seqs 128`, `--no-enable-prefix-caching`, `--limit-mm-per-prompt '{"image":0}'`. The flags were identical on every GPU.

Prefix caching was **off**, so repeated prompts could not be served from cache. Speculative decoding (the model's MTP head) was also **off**, because random prompts make draft acceptance meaningless. The vLLM recipe turns MTP on, so real text may run faster than these figures. The KV cache type was left on auto; vLLM chose FP8 (`fp8_ds_mla`) for the sparse-attention layers on both GPUs. Asking for plain `fp8` fails with this model.

## Results

| Tier | SKU | $/hr | Output tok/s (c32) | TTFT med (ms) | Output tokens per $1 | $/1M out tokens |
|---|---|---:|---:|---:|---:|---:|
| Smallest tested fit | `gpu_1x_pro_6000_blackwell_low_storage` | 2.19 | 1344.3 | 388.9 | 2.21M | 0.453 |
| Faster | `gpu_1x_H100_SXM5` | 3.43 | 2432.7 | 182.0 | 2.55M | 0.392 |

Rates are the live list price on the capture date. Tokens per $1 is `tok/s × 3600 / ($/hr)`, and $/1M is `$/hr × 1,000,000 / (tok/s × 3600)`, both from the one-decimal rate. They assume the GPU is kept busy at concurrency 32. Every request succeeded at every level on both GPUs.

### Full sweep

| Concurrency | PRO 6000 tok/s | PRO 6000 TTFT med (ms) | H100 SXM5 tok/s | H100 SXM5 TTFT med (ms) |
|---:|---:|---:|---:|---:|
| 1 | 81.5 | 34.7 | 168.1 | 42.1 |
| 8 | 493.5 | 123.4 | 928.8 | 136.4 |
| 16 | 829.7 | 210.8 | 1581.8 | 136.6 |
| **32** | **1344.3** | **388.9** | **2432.7** | **182.0** |
| 64 | 2020.7 | 759.4 | 3591.0 | 357.3 |

The two repeat runs at concurrency 32 gave 1336.7 and 1337.0 tok/s on the PRO 6000, and 2378.8 and 2390.6 tok/s on the H100. The headline run was the fastest of the three on both cards, by up to 0.6% and 2.3%. The concurrency 1 row is only five requests, so treat it as a rough guide.

### What more hardware buys
The H100 SXM5 is **1.8×** the PRO 6000 on output tokens at concurrency 32 and cuts the median first-token wait from 389 ms to 182 ms. It costs 1.6× as much per hour, so when it is kept busy it is also the better value: $0.392 per million output tokens against $0.453.

The PRO 6000 has the lower hourly rate and more memory. vLLM had room for about 2.4 million tokens of KV cache on it, against about 1.5 million on the H100. That matters for long prompts, which this test did not measure.

### Screenshots

These cards show the measured mean, median and p99 from the bench output.

**gpu_1x_pro_6000_blackwell_low_storage** — $2.19/hr — smallest tested fit

vllm — 1344.3 output tok/s @ c32:
![gpu_1x_pro_6000_blackwell_low_storage vllm](./images/1xBlackwell-vllm-showcase.png)

**gpu_1x_H100_SXM5** — $3.43/hr — faster

vllm — 2432.7 output tok/s @ c32:
![gpu_1x_H100_SXM5 vllm](./images/1xH100-vllm-showcase.png)

## Notes
- **License:** the weights use the Mistral 5 Ecosystem Open-Weight License, not Apache or MIT. Model-as-a-service businesses, and companies with more than $1 billion in yearly revenue, need a separate agreement with Mistral. Temporary internal benchmarking is allowed. Read the [license](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/LICENSE.md) before you deploy.
- **H100 setup:** CUDA first failed on the H100 VM with `Error 802: system not yet initialized`. Setting `options nvidia NVreg_NvLinkDisable=1` in `/etc/modprobe.d/` and reloading the driver fixed it. This is for single-GPU use only; do not use it on a multi-GPU NVLink system.
- This is a throughput test with short random prompts. It does not measure answer quality, long context, images or tool use.
- Raw bench text and JSON, `nvidia-smi` taken while the server was running, serve logs and `DONE` for each successful GPU are under `results/raw/nemochonk-nano-95b/`. The exact bench command and engine digest are in `run-config.json` there, and the serve flags are in each GPU's `serve-args.txt`.

## Conclusion
Rent the H100 SXM5 if you will keep it busy: it is 1.8× faster and costs less per token. Rent the RTX PRO 6000 if you want the lowest hourly rate or the extra memory. Skip the A100, A6000 and L40S for this checkpoint, because vLLM will not load it on them.

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `mistralai/NemoChonk-Nano-95B-A7B-Preview` · **Revision:** `001e8a39c5a0559a4da5683056bcc5547f0a2a18`.

**Weights:** published MXFP4 checkpoint, no further quantization · **KV cache:** auto (FP8 on the sparse-attention layers).

**Engine:** vLLM `0.36.0rc1.dev929+g5a75d5f1a` (`vllm/vllm-openai@sha256:c99338b3803c0e18f6f7d46994a286a14585694f00c35e424049df3219ae1964`, the same digest on every GPU). Pull by digest: the `nightly` tag moves.

**Tested workload:** 128 input + 128 output tokens; concurrency 1, 8, 16, 32, and 64. **Configured context limit:** 8,192 tokens; this was not an 8,192-token workload test.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-12-28) | List rate checked 2026-12-28 |
|---|---|---|---:|---:|
| 1 × NVIDIA RTX PRO 6000 Blackwell | `gpu_1x_pro_6000_blackwell_low_storage` | 96 / 96 GB | $2.19/hour | $2.19/hour |
| 1 × NVIDIA H100 SXM5 | `gpu_1x_H100_SXM5` | 80 / 80 GB | $3.43/hour | $3.43/hour |

Prices are USD for the whole configuration. Results and cost comparisons above use the capture-date rates. These are dated quotes from Massed Compute inventory, not live prices or reservations. Confirm price and capacity before launch.

**Manual setup required:** no verified one-click recipe reproduces this exact checkpoint and engine configuration. Select a SKU above and configure the workload from Technique; the link below does not preselect a GPU or install NemoChonk.

**[Open Massed Compute — choose a NemoChonk benchmark GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=nemochonk-nano-95b-footer)**

If the exact configuration is unavailable, check again later or choose another configuration manually. The results above do not establish performance on a different GPU or recipe. Review the applicable billing confirmation before launching; opening this link does not launch a VM.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=nemochonk-nano-95b-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
