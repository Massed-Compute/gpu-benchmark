# gpt-oss-120b on one RTX PRO 6000 Blackwell

### Last Edit Date:
MC - 2026.12.03

## What we measured

One **RTX PRO 6000 Blackwell, 96 GB**, served the official `openai/gpt-oss-120b` MXFP4 checkpoint. Across three measured runs at concurrency 32, mean aggregate output throughput was **1,450.7 tokens/second**, with a sample standard deviation of **0.3 tokens/second**. At the capture price of **$2.19/hour**, that is **$0.419 per million output tokens** under this short synthetic workload at full measured throughput.

This is aggregate throughput across concurrent requests, not one user receiving 1,450 tokens/second. These are short runs, not a long-duration reliability or production-load test. Setup time, idle time, prompt length, reasoning, and workload mix can change the cost per useful answer substantially.

Capture: **December 2, 2026**. Price rechecked: **December 3, 2026**, unchanged at $2.19/hour for `gpu_1x_pro_6000_blackwell`. Capacity is a snapshot, not a reservation or a promise about incoming inventory.

## Reproducible configuration

| Setting | Captured value |
|---|---|
| Model | `openai/gpt-oss-120b` |
| Immutable revision | `b5c939de8f754692c1647ca79fbf85e8c1e70f8a` |
| Weights | Native MXFP4; not NVFP4 |
| Engine | vLLM 0.32.0 |
| Container | `vllm/vllm-openai:v0.32.0` |
| Image digest | `sha256:befccf0e7e4089aa23926bb6f887a85c0d46c2a99e6de5c5ffdf5cb7957c5b34` |
| GPUs / tensor parallelism | 1 / 1 |
| Context limit for throughput runs | 8,192 tokens |
| KV cache / attention | bfloat16 / `TRITON_ATTN` |
| GPU memory utilization | 0.92 |
| Maximum batched tokens | 16,384 |
| Prefix caching | Disabled |
| Workload | Random 128-token input, 128-token output, ignore EOS, unlimited request arrival rate |
| Concurrency / requests per measured run | 1 / 5; 8 / 40; 32 / 160 |
| Repeats | One warmup per concurrency, then three measured runs per concurrency |

The client measures wall time including HTTP against one long-lived server. Warmup runs are excluded below. The very small c1 sample limits the usefulness of its tail latency. Repeated benchmark prompts are not representative of answer quality.

The captured runner is [remote_repeats.sh](../scripts/gpt-oss-120b/remote_repeats.sh); the separate replay/long-context runner is [remote_verify.sh](../scripts/gpt-oss-120b/remote_verify.sh). The commands, revision, engine metadata, native JSON, and server logs are retained alongside the results.

## Primary results

| Concurrent requests | Mean aggregate output tok/s | Sample SD | Mean of run median TTFT | Mean of run p95 TTFT | Mean of run p95 end-to-end latency | Failed / completed requests | Compute $ / 1M output tokens |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 183.0 | 0.5 | 27.9 ms | 28.4 ms | 699.9 ms | 0 / 15 | 3.324 |
| 8 | 670.6 | 2.3 | 81.0 ms | 89.6 ms | 1,577.0 ms | 0 / 120 | 0.907 |
| 32 | 1,450.7 | 0.3 | 193.6 ms | 228.6 ms | 2,906.2 ms | 0 / 480 | 0.419 |

Latency columns average each run's reported percentile; they are **not pooled percentiles**. All nine measured primary runs completed without reported failures. The c32 throughput range was 1,450.5–1,451.1 tokens/second. The cost calculation uses the unrounded mean: `2.19 × 1,000,000 / (3,600 × output_throughput)`.

![PRO 6000 throughput and latency from three measured repeats](./images/1xBlackwell-vllm-showcase.png)

[Primary raw capture](../results/raw/gpt-oss-120b/gpu_1x_pro_6000_blackwell/mxfp4-1gpu/) · [Calculation script](../scripts/gpt-oss-120b/summarize_pro6000.py) · [Machine-readable summary](./pro-6000-summary.json)

## Independent replay and memory

A second retained capture using the same pinned configuration reached **1,453.5 output tokens/second at c32**, or **0.19% above** the primary mean. Its sample standard deviation was **15.9 tokens/second**, with a range of 1,442.6–1,471.8. All nine replay measurements also reported zero failures. This is a useful reproducibility check, not evidence that every host or workload will match these numbers.

The primary startup took **80 seconds** from container start to `/v1/models` readiness with both the image and weights already present; replay startup took **91 seconds**. These times exclude VM boot, container pull, and model download. They are not launch-to-first-answer times.

The server reserves memory according to `--gpu-memory-utilization 0.92`. Observed high GPU allocation is therefore not the minimum VRAM the weights require. The separate long-context server log reports approximately **66.14 GiB for model loading**, plus KV cache and runtime overhead. Advertised GPU memory is 96 GB; do not equate advertised GB with measured GiB.

[Replay raw capture](../results/raw/gpt-oss-120b/gpu_1x_pro_6000_blackwell/mxfp4-1gpu-replay/)

## Long context is a separate experiment

The replay also started a server with a **131,072-token configured context limit**. That is distinct from the 8,192-token throughput configuration above. The longest measured prompt was **120,000 input tokens plus 256 output tokens**, not a full 131,072-token request.

| Input tokens | Concurrency | Completed / failed | Median first-token latency | Median end-to-end latency |
|---:|---:|---:|---:|---:|
| 32,000 | 1 | 3 / 0 | 2.686 s | 4.259 s |
| 32,000 | 4 | 8 / 0 | 6.589 s | 13.499 s |
| 120,000 | 1 | 2 / 0 | 25.367 s | 27.410 s |

These small samples demonstrate that these requests completed in this configuration. They do not establish a long-context service-level guarantee. A 120K prompt had about a 25-second wait for the first token, which matters for interactive use.

[Long-context and endpoint evidence](../results/raw/gpt-oss-120b/gpu_1x_pro_6000_blackwell/mxfp4-1gpu-ctx131072/)

## Choosing a GPU

The [earlier A100 captures](./gpt-oss-120b.md) used the same model revision and vLLM configuration but were collected on another date without this three-repeat protocol. Treat comparisons as **indicative, not a controlled A/B**. This report does not establish the least expensive available fit, an H100 performance advantage, or answer quality. It also does not generalize to all 70B–120B models or other quantizations.

Use the PRO 6000 numbers when evaluating this specific pinned workload and memory configuration. For a buying decision, consider your actual prompt length, concurrency, latency tolerance, hourly price, and time spent downloading or idle—not just maximum aggregate output throughput.

## Manual setup

See [the pinned setup instructions](./pro-6000-setup.md). They preserve the captured revision, image digest, context and cache settings, bind the endpoint to localhost, and use SSH tunneling for access. The repeated benchmark script is provided separately from the serving recipe.

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `openai/gpt-oss-120b` · **Revision:** `b5c939de8f754692c1647ca79fbf85e8c1e70f8a`

**Weights / quantization:** MXFP4 · **KV cache:** bfloat16 · **Engine:** vLLM 0.32.0, digest recorded above.

**Tested throughput workload:** 128 input + 128 output tokens, concurrency 1/8/32. **Configured context:** 8,192 tokens. A separate 131,072-context server completed the 32K and 120K prompt tests described above.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate (2026-12-02) | List rate checked 2026-12-03 |
|---|---|---|---:|---:|
| 1 × RTX PRO 6000 Blackwell | `gpu_1x_pro_6000_blackwell` | 96 / 96 GB | $2.19/hour | $2.19/hour |

Prices are USD for the whole configuration. Cost calculations use the capture rate. This is a dated price, not a reservation; confirm current price and capacity before launch. Setup and idle time are billed separately from useful generation time.

**Manual setup required.** This link opens the public website; it does not select the GPU, install this model, or reproduce the benchmark automatically. Sign in, choose the exact SKU and an Ubuntu image with NVIDIA drivers, review billing, and follow the pinned setup instructions.

[Open Massed Compute to select this GPU manually](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=gpt-oss-120b-pro-6000-blackwell-footer)

If the configuration is unavailable, check again later or choose another configuration manually. These results do not establish performance on that alternative. Opening the link does not launch a VM.

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=gpt-oss-120b-pro-6000-blackwell-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
