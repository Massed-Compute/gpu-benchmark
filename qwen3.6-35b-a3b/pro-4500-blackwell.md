# Qwen3.6-35B-A3B (NVFP4) on one RTX PRO 4500 Blackwell

### Last Edit Date:
MC - 2026.12.22

## What we measured

One **RTX PRO 4500 Blackwell, 32 GB**, served NVIDIA's NVFP4 build of Qwen3.6-35B-A3B, `nvidia/Qwen3.6-35B-A3B-NVFP4`. Across three measured runs at concurrency 32, mean aggregate output throughput was **1,344.5 tokens/second**, with a sample standard deviation of **4.7 tokens/second**. At the capture price of **$0.92/hour**, that is **$0.190 per million output tokens** under this short synthetic workload at full measured throughput.

This is aggregate throughput across concurrent requests, not one user receiving 1,344 tokens/second. A single request ran at **186.0 tokens/second**. These are short runs, not a long-duration reliability or production-load test. Setup time, idle time, prompt length, reasoning, and workload mix can change the cost per useful answer substantially.

Capture and price check: **December 7, 2026**, $0.92/hour for `gpu_1x_pro_4500_blackwell`. Capacity is a snapshot, not a reservation or a promise about incoming inventory.

## Why this checkpoint

Qwen3.6-35B-A3B is a mixture-of-experts model: about 35B total parameters, about 3B active per token. **Active parameters do not set weight memory; all experts must be resident.** The BF16 checkpoint is about 72 GB and the FP8 checkpoint is about 37.5 GB, so neither fits a 32 GB card. NVIDIA's build is mixed precision: the MoE experts, shared expert and `lm_head` are stored as NVFP4 4-bit weights with 16-bit activations (W4A16), and the attention projections are FP8. Its safetensors total **23.4 GB** (23,424,338,320 bytes), and vLLM reported **19.44 GiB** for model loading on this card. On this GPU, vLLM 0.34.0 logged that it found no native FP4 compute support and ran the 4-bit layers through its weight-only Marlin kernel; the FP8 layers used FlashInfer FP8 kernels.

The checkpoint is published under the [Apache 2.0 license](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/LICENSE) by NVIDIA from the Apache-2.0 Qwen base. This report measures speed and memory only. It does not measure answer quality, and NVFP4 output is not guaranteed to match BF16 output. NVIDIA publishes its own accuracy comparison on the [model card](https://huggingface.co/nvidia/Qwen3.6-35B-A3B-NVFP4).

## Reproducible configuration

| Setting | Captured value |
|---|---|
| Model | `nvidia/Qwen3.6-35B-A3B-NVFP4` |
| Immutable revision | `1355db6a052410cfd62085d94b58866fd0f2c3c5` |
| Weights | ModelOpt mixed precision: experts, shared expert and `lm_head` NVFP4 W4A16; attention projections FP8 |
| 4-bit kernel on this GPU | Marlin, weight-only (vLLM logged no native FP4 compute support) |
| Engine | vLLM 0.34.0 |
| Container | `vllm/vllm-openai:v0.34.0` |
| Image digest | `sha256:20fdb089454afbb324efa4110a2c025ff7b27cc1a086e07aa580b18df8ad1ce1` |
| GPUs / tensor parallelism | 1 / 1 |
| CPU offload | None |
| Context limit for throughput runs | 8,192 tokens |
| KV cache / attention | vLLM default for this model (`auto`) |
| Image and video inputs | Disabled (`--limit-mm-per-prompt '{"image":0,"video":0}'`); text only |
| Reasoning parser | `qwen3` |
| GPU memory utilization | 0.92 |
| Maximum batched tokens | 16,384 |
| Prefix caching | Disabled |
| Workload | Random 128-token input, 128-token output, ignore EOS, unlimited request arrival rate |
| Concurrency / requests per measured run | 1 / 5; 8 / 40; 32 / 160 |
| Repeats | One warmup per concurrency, then three measured runs per concurrency |

The benchmark client runs inside the server container and measures wall time including loopback HTTP to `127.0.0.1`, against one long-lived server, on `/v1/completions` (no chat template, no thinking). Warmup runs are excluded below. The very small c1 sample limits the usefulness of its tail latency. Repeated benchmark prompts are not representative of answer quality.

The captured runner is [remote_pro4500_nvfp4.sh](../scripts/qwen3.6-35b-a3b/remote_pro4500_nvfp4.sh); the replay, long-context and endpoint runner is [remote_pro4500_verify.sh](../scripts/qwen3.6-35b-a3b/remote_pro4500_verify.sh). Engine metadata, native JSON, a one-second VRAM trace, and server logs are retained alongside the results.

## Primary results

| Concurrent requests | Mean aggregate output tok/s | Sample SD | Mean of run median TTFT | Mean of run p95 TTFT | Mean of run median TPOT | Mean of run p95 end-to-end latency | Failed / completed requests | Compute $ / 1M output tokens |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 186.0 | 0.2 | 24.0 ms | 26.5 ms | 5.2 ms | 690.8 ms | 0 / 15 | 1.374 |
| 8 | 705.2 | 4.2 | 77.9 ms | 88.9 ms | 10.8 ms | 1,470.1 ms | 0 / 120 | 0.362 |
| 32 | 1,344.5 | 4.7 | 260.4 ms | 275.8 ms | 22.1 ms | 3,082.0 ms | 0 / 480 | 0.190 |

Latency columns average each run's reported percentile; they are **not pooled percentiles**. All nine measured primary runs completed without reported failures. The c32 throughput range was 1,340.8–1,349.8 tokens/second. At c32 the median time per output token was 22.1 ms, about 45 tokens/second for each of the 32 streams. The cost calculation uses the unrounded mean: `0.92 × 1,000,000 / (3,600 × output_throughput)`. It assumes the GPU is busy for the whole hour.

![PRO 4500 throughput from three measured repeats](./images/1xPRO4500-vllm-showcase.png)

[Primary raw capture](../results/raw/qwen3.6-35b-a3b/gpu_1x_pro_4500_blackwell/nvfp4-1gpu/) · [Calculation script](../scripts/qwen3.6-35b-a3b/summarize_pro4500.py) · [Machine-readable summary](./pro-4500-summary.json)

## Replay, startup and memory

A second capture with the same pinned configuration, on a **fresh server start on the same VM**, reached **1,331.7 output tokens/second at c32**, or **0.95% below** the primary mean (sample SD 2.4, range 1,329.7–1,334.3). All nine replay measurements reported zero failures. Because it ran on the same host, it checks server-start and run-to-run stability, not host-to-host variation.

| Setup step (primary capture) | Time |
|---|---:|
| Pull `vllm/vllm-openai:v0.34.0` | 110 s |
| Download pinned weights (23.4 GB) | 124 s |
| Container start to `/v1/models` ready, weights on disk | about 190 s, primary and replay (10 s poll resolution) |
| Image pull start to ready, total | about 7 min 5 s |

VM provisioning time before the runner starts is not included. In the server log, model loading took about 15 seconds (7.2 s of it reading weights); engine initialization (memory profiling, KV cache allocation and warmup, including 10 seconds of CUDA graph capture) took 141 seconds.

The server reserves memory according to `--gpu-memory-utilization 0.92`. Peak used memory in the VRAM trace was **29,121 MiB of 32,623 MiB**. That reflects vLLM's pre-allocation under 0.92, not the minimum the weights require; the trace starts once the server is ready, so it excludes model load. Model loading itself took 19.44 GiB, and vLLM allocated most of the remainder to KV cache and runtime buffers. Advertised GPU memory is 32 GB; do not equate advertised GB with measured GiB.

[Replay raw capture](../results/raw/qwen3.6-35b-a3b/gpu_1x_pro_4500_blackwell/nvfp4-1gpu-replay/)

## Long context is a separate experiment

A third server started with a **131,072-token configured context limit** and the same other flags. That is distinct from the 8,192-token throughput configuration above. vLLM reported a KV cache of **268,486 tokens**, a maximum concurrency of **2.05 full-length requests**. Qwen3.6 uses 30 linear-attention and 10 full-attention layers, which keeps per-token KV memory small. The longest measured prompt was **120,000 input tokens plus 256 output tokens**, not a full 131,072-token request.

| Input tokens | Concurrency | Completed / failed | Median first-token latency | Median end-to-end latency |
|---:|---:|---:|---:|---:|
| 32,000 | 1 | 3 / 0 | 2.398 s | 3.940 s |
| 32,000 | 4 | 8 / 0 | 6.152 s | 12.235 s |
| 120,000 | 1 | 2 / 0 | 16.911 s | 19.038 s |

These small samples demonstrate that these requests completed in this configuration. They do not establish a long-context service-level guarantee. A 120K prompt waited about 17 seconds for the first token, which matters for interactive use. The model card lists a 262K context; this card was not tested beyond 131,072.

[Long-context and endpoint evidence](../results/raw/qwen3.6-35b-a3b/gpu_1x_pro_4500_blackwell/nvfp4-1gpu-longctx/)

## Endpoint check

The long-context server answered three real `/v1/chat/completions` requests, retained as `chat-*.json`. With thinking disabled, a Fibonacci-function request returned correct-looking code (not executed) in 0.55 s (100 output tokens). With thinking enabled, a cost-arithmetic request returned 1,582 tokens, including its reasoning, in 8.34 s and reached the correct answer. Thinking is on by default for this model and consumes the output budget. Pass `"chat_template_kwargs": {"enable_thinking": false}` for short answers.

One reply was factually wrong. Asked to define NVFP4, the model described its element format as two exponent bits and two mantissa bits; the format is E2M1, with one mantissa bit. Treat this endpoint check as proof that the API works, not as a quality evaluation.

## Choosing a GPU

The same pinned NVFP4 benchmark on one [RTX PRO 6000 Blackwell](./pro-6000-nvfp4.md) (December 22) reached 2,439.1 output tokens/second at c32, 1.81 times this card, at $2.19/hour or $0.249 per million output tokens. The PRO 4500 was cheaper per token at every concurrency tested; the PRO 6000 was faster and had room for about 23 full-length 131K requests by vLLM's calculation.

The [earlier Qwen3.6-35B-A3B captures](./qwen3.6-35b-a3b.md) on one H100 and one RTX PRO 6000 used the **BF16** checkpoint, a July 2026 vLLM nightly, FP8 KV cache, vLLM's default prefix-caching setting (no flag recorded), context limits of 8,192 (PRO 6000) and 4,096 (H100), and a single run each. They measured 1,254.3 (H100) and 1,073.8 (PRO 6000) output tokens/second at c32. Different weights, engine, and protocol make that comparison **indicative, not a controlled A/B**: it does not show the PRO 4500 is faster than those cards for the same checkpoint, and it says nothing about quality differences between BF16 and NVFP4.

Use the PRO 4500 numbers when evaluating this specific pinned NVFP4 workload. Choose a larger card if you need BF16 or FP8 weights, more than about two concurrent full-length 131K requests, or other models on the same GPU. This report did not test Whisper, embedding, or other models sharing the card.

## Manual setup

See [the pinned setup instructions](./pro-4500-setup.md). They preserve the captured revision, image digest, context and cache settings, bind the endpoint to localhost, and use SSH tunneling for access. The repeated benchmark script is provided separately from the serving recipe.

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `nvidia/Qwen3.6-35B-A3B-NVFP4` · **Revision:** `1355db6a052410cfd62085d94b58866fd0f2c3c5`

**Weights / quantization:** NVFP4 (ModelOpt) · **KV cache:** vLLM default (`auto`) · **Engine:** vLLM 0.34.0, digest recorded above.

**Tested throughput workload:** 128 input + 128 output tokens, concurrency 1/8/32. **Configured context:** 8,192 tokens. A separate 131,072-context server completed the 32K and 120K prompt tests described above.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-12-07) | List rate checked 2026-12-22 |
|---|---|---|---:|---:|
| 1 × RTX PRO 4500 Blackwell | `gpu_1x_pro_4500_blackwell` | 32 / 32 GB | $0.92/hour | $0.92/hour |

Prices are USD for the whole configuration. Cost calculations use the capture rate. This is a dated price, not a reservation; confirm current price and capacity before launch. Setup and idle time are billed separately from useful generation time.

**Manual setup required.** This link opens the public website; it does not select the GPU, install this model, or reproduce the benchmark automatically. Sign in, choose the exact SKU and an Ubuntu image with NVIDIA drivers, review billing, and follow the pinned setup instructions.

[Open Massed Compute to select this GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=qwen3.6-35b-a3b-pro-4500-blackwell-footer)

If the configuration is unavailable, check again later or choose another configuration manually. These results do not establish performance on that alternative. Opening the link does not launch a VM.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=qwen3.6-35b-a3b-pro-4500-blackwell-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
