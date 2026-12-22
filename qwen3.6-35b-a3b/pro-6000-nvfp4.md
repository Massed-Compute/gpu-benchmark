# Qwen3.6-35B-A3B (NVFP4) on one RTX PRO 6000 Blackwell

### Last Edit Date:
MC - 2026.12.22

## What we measured

One **RTX PRO 6000 Blackwell, 96 GB**, served NVIDIA's NVFP4 build of Qwen3.6-35B-A3B, `nvidia/Qwen3.6-35B-A3B-NVFP4`. Across three measured runs at concurrency 32, mean aggregate output throughput was **2,439.1 tokens/second**, with a sample standard deviation of **13.0 tokens/second**. At the capture price of **$2.19/hour**, that is **$0.249 per million output tokens** under this short synthetic workload at full measured throughput.

The same pinned benchmark ran on one [RTX PRO 4500 Blackwell, 32 GB](./pro-4500-blackwell.md) on December 7. **At concurrency 32 the PRO 6000 was 1.81 times as fast, and each output token cost about 31% more.** The PRO 6000 is the choice for speed and memory headroom. The PRO 4500 is the choice for cost per token on this workload.

These are aggregate figures across concurrent requests, not one user's speed. A single request ran at **248.8 tokens/second**. These are short runs, not a long-duration reliability or production-load test. Setup time, idle time, prompt length, reasoning, and workload mix can change the cost per useful answer substantially.

Capture and price check: **December 22, 2026**, $2.19/hour for `gpu_1x_pro_6000_blackwell`. Capacity is a snapshot, not a reservation.

## PRO 4500 and PRO 6000 compared

| Concurrent requests | PRO 4500 tok/s | PRO 6000 tok/s | PRO 6000 speed | PRO 4500 median TTFT | PRO 6000 median TTFT | PRO 4500 $ / 1M | PRO 6000 $ / 1M |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 186.0 | 248.8 | 1.34x | 24 ms | 17 ms | 1.374 | 2.445 |
| 8 | 705.2 | 1,097.0 | 1.56x | 78 ms | 71 ms | 0.362 | 0.555 |
| 32 | 1,344.5 | 2,439.1 | 1.81x | 260 ms | 125 ms | 0.190 | 0.249 |

![PRO 4500 and PRO 6000 throughput and cost](./images/pro4500-vs-pro6000-nvfp4.png)

Both captures used the same model revision, container digest, server flags, NVIDIA driver (595.91.07), and benchmark script, and vLLM selected the same Marlin 4-bit kernel on both. They ran on different days, on one host per GPU, so host-to-host variation is not measured. The PRO 6000 advantage grows with load: 1.34x for one request, 1.56x for eight, 1.81x for 32. Neither card was tested above 32 concurrent requests, so this does not show where either one stops scaling.

The hourly price is 2.38 times higher and the measured throughput gain is smaller than that at every concurrency, which is why the PRO 4500 costs less per token here.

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

The benchmark client runs inside the server container and measures wall time including loopback HTTP to `127.0.0.1`, against one long-lived server, on `/v1/completions` (no chat template, no thinking). Warmup runs are excluded below. The very small c1 sample limits the usefulness of its tail latency.

The runners were first written for the PRO 4500 capture and take the SKU as a setting, so both cards ran the same files: [remote_pro4500_nvfp4.sh](../scripts/qwen3.6-35b-a3b/remote_pro4500_nvfp4.sh) and, for the replay, long-context and endpoint checks, [remote_pro4500_verify.sh](../scripts/qwen3.6-35b-a3b/remote_pro4500_verify.sh). For why this checkpoint and how its precision is mixed, see the [PRO 4500 report](./pro-4500-blackwell.md#why-this-checkpoint).

## Primary results

| Concurrent requests | Mean aggregate output tok/s | Sample SD | Mean of run median TTFT | Mean of run p95 TTFT | Mean of run median TPOT | Mean of run p95 end-to-end latency | Failed / completed requests | Compute $ / 1M output tokens |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 248.8 | 0.3 | 17.0 ms | 20.1 ms | 3.9 ms | 516.0 ms | 0 / 15 | 2.445 |
| 8 | 1,097.0 | 5.7 | 71.0 ms | 83.6 ms | 6.8 ms | 942.1 ms | 0 / 120 | 0.555 |
| 32 | 2,439.1 | 13.0 | 124.7 ms | 145.4 ms | 12.2 ms | 1,708.3 ms | 0 / 480 | 0.249 |

Latency columns average each run's reported percentile; they are **not pooled percentiles**. All nine measured primary runs completed without reported failures. The c32 throughput range was 2,426.0–2,452.1 tokens/second. At c32 the median time per output token was 12.2 ms, about 82 tokens/second for each of the 32 streams. The cost calculation uses the unrounded mean: `2.19 × 1,000,000 / (3,600 × output_throughput)`. It assumes the GPU is busy for the whole hour.

![PRO 6000 throughput from three measured repeats](./images/1xPRO6000-nvfp4-vllm-showcase.png)

[Primary raw capture](../results/raw/qwen3.6-35b-a3b/gpu_1x_pro_6000_blackwell/nvfp4-1gpu/) · [Calculation script](../scripts/qwen3.6-35b-a3b/summarize_pro6000.py) · [Machine-readable summary](./pro-6000-nvfp4-summary.json)

## Replay, startup and memory

A second capture with the same pinned configuration, on a **fresh server start on the same VM**, reached **2,458.7 output tokens/second at c32**, or **0.80% above** the primary mean (sample SD 11.6, range 2,447.0–2,470.1). All nine replay measurements reported zero failures. It checks server-start and run-to-run stability, not host-to-host variation.

| Setup step (primary capture) | Time |
|---|---:|
| Pull `vllm/vllm-openai:v0.34.0` | 115 s |
| Download pinned weights (23.4 GB) | 142 s |
| Container start to `/v1/models` ready, weights on disk | 180 s primary, 191 s replay (10 s poll resolution) |
| Image pull start to ready, total | about 7 min 20 s |

VM provisioning time before the runner starts is not included.

Peak used memory in the VRAM trace was **87,411 MiB of 97,887 MiB**. That reflects vLLM's pre-allocation under `--gpu-memory-utilization 0.92`, not what the model needs: loading the weights took 19.44 GiB, the same as on the PRO 4500. The rest is mostly KV cache.

[Replay raw capture](../results/raw/qwen3.6-35b-a3b/gpu_1x_pro_6000_blackwell/nvfp4-1gpu-replay/)

## Long context is a separate experiment

A third server started with a **131,072-token configured context limit** and the same other flags. vLLM reported a KV cache of **3,111,902 tokens**, a maximum concurrency of **23.74 full-length requests**, against 2.05 on the PRO 4500. That is vLLM's capacity calculation; 23 full-length requests were not run. The longest measured prompt was **120,000 input tokens plus 256 output tokens**.

| Input tokens | Concurrency | Completed / failed | Median first-token latency | Median end-to-end latency | PRO 4500 median first-token latency |
|---:|---:|---:|---:|---:|---:|
| 32,000 | 1 | 3 / 0 | 0.982 s | 2.100 s | 2.398 s |
| 32,000 | 4 | 8 / 0 | 2.429 s | 5.342 s | 6.152 s |
| 120,000 | 1 | 2 / 0 | 6.317 s | 7.705 s | 16.911 s |

These small samples demonstrate that these requests completed in this configuration. They do not establish a long-context service-level guarantee. The model card lists a 262K context; this card was not tested beyond 131,072.

[Long-context and endpoint evidence](../results/raw/qwen3.6-35b-a3b/gpu_1x_pro_6000_blackwell/nvfp4-1gpu-longctx/)

## Endpoint check

The long-context server answered three real `/v1/chat/completions` requests, retained as `chat-*.json`. With thinking disabled, a Fibonacci-function request returned correct-looking code (not executed) in 0.47 s (114 output tokens). With thinking enabled, a cost-arithmetic request returned 1,721 tokens, including its reasoning, in 6.67 s and reached the correct answer. Asked what NVFP4 is, the model gave a vague answer that did not describe the format. Treat this as proof that the API works, not as a quality evaluation.

## Choosing a GPU

- **Lowest cost per token on this workload:** the PRO 4500, at every concurrency tested.
- **Faster responses, or more throughput from one GPU:** the PRO 6000.
- **Many long prompts at once, or BF16 weights (about 72 GB):** the PRO 6000. The PRO 4500 cannot hold the BF16 or FP8 checkpoints.

The [July BF16 captures](./qwen3.6-35b-a3b.md) used different weights, a vLLM nightly, FP8 KV cache, and single runs. Comparing them with this page is **indicative, not a controlled A/B**. Two PRO 4500s were not tested against one PRO 6000. Speed and memory were measured here; answer quality was not.

## Manual setup

See [the pinned setup instructions](./pro-6000-nvfp4-setup.md).

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `nvidia/Qwen3.6-35B-A3B-NVFP4` · **Revision:** `1355db6a052410cfd62085d94b58866fd0f2c3c5`

**Weights / quantization:** NVFP4 (ModelOpt) · **KV cache:** vLLM default (`auto`) · **Engine:** vLLM 0.34.0, digest recorded above.

**Tested throughput workload:** 128 input + 128 output tokens, concurrency 1/8/32. **Configured context:** 8,192 tokens. A separate 131,072-context server completed the 32K and 120K prompt tests described above.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-12-22) | List rate checked 2026-12-22 |
|---|---|---|---:|---:|
| 1 × RTX PRO 6000 Blackwell | `gpu_1x_pro_6000_blackwell` | 96 / 96 GB | $2.19/hour | $2.19/hour |

Prices are USD for the whole configuration. Cost calculations use the capture rate. This is a dated price, not a reservation; confirm current price and capacity before launch. Setup and idle time are billed separately from useful generation time.

**Manual setup required.** This link opens the public website; it does not select the GPU, install this model, or reproduce the benchmark automatically. Sign in, choose the exact SKU and an Ubuntu image with NVIDIA drivers, review billing, and follow the pinned setup instructions.

[Open Massed Compute to select this GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=qwen3.6-35b-a3b-pro-6000-nvfp4-footer)

If the configuration is unavailable, check again later or choose another configuration manually. These results do not establish performance on that alternative. Opening the link does not launch a VM.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=qwen3.6-35b-a3b-pro-6000-nvfp4-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
