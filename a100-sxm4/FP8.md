# Qwen3-235B FP8 on eight A100 SXM4 GPUs

**December 30, 2026 · Startup failed before inference.** The container detected eight 80 GB A100 SXM4 GPUs. vLLM 0.27.1 selected Marlin for the dense FP8 layers, then rejected the forced Triton mixture-of-experts backend during model initialization. The kernel declined this checkpoint’s quantization scheme, with static 128 × 128 weight blocks and dynamic 1 × 128 activation groups. The server never became ready. No request latency, throughput or cost per million tokens was measured.

The run used Qwen/Qwen3-235B-A22B-FP8 at revision `39eb2b067ea6b8e3e1dd97d3cd0c7ffeaf3e1a35`, four-way tensor parallelism, two pipeline stages and FP8 KV cache. The failure applies to this configuration. It does not establish a memory limit or rule out the same weights with another backend.

[Worker errors](../results/raw/a100-sxm4/gpu_8x_A100_SXM4/qwen235b-fp8-initialization/worker-errors.txt) · [Configuration](../results/raw/a100-sxm4/gpu_8x_A100_SXM4/qwen235b-fp8-initialization/run.json)

The historical [four-card Blackwell setup](https://github.com/Massed-Compute/gpu-benchmark/pull/46) used the same image digest and four-way tensor parallelism on a single pipeline stage. Its model revision was not recorded. The eight-card configuration added a second pipeline stage. It retained the requested Triton backend, FP8 KV cache and 8,192-token maximum context. The planned 128-input, 128-output workload never ran, so no completion marker is present.

For the successful configuration, use the [BF16 report and runner](./a100-sxm4.md).

<!-- benchmark-footer:start -->
## Reproduce the setup

Choose **8 × A100 SXM4 (80 GB each, 640 GB total)**, SKU `gpu_8x_A100_SXM4`, and Ubuntu Server 24.04. The whole node was $11.36/hour at capture and at the inventory check on December 30, 2026. Verify price and capacity before confirming a rental.

No verified link preselects this SKU and model. [Open Massed Compute — choose a configuration manually.](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=a100-sxm4-fp8-footer) Opening the link starts no rental. If the eight-card option is unavailable, check again later.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=a100-sxm4-fp8-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
