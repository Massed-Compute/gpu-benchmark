# Fine-tuning a 70B model on eight A100 SXM4s

On December 30, 2026, we ran 64 LoRA optimizer updates on 512 GSM8K training examples in **118.29 seconds**. The training loop cost **$0.37** at the list rate. The entire rental, including provisioning, downloads, setup retries, verification and copying the adapter, came to an estimated **$3.34**.

![The training loop accounted for 11.2% of rental time. All other activities accounted for 88.8%.](./images/lora-cost.png)

| Measurement | Result |
|---|---:|
| All 512 examples, including warmup | 4.328 examples/s |
| 480 examples after the first four updates | 4.432 examples/s |
| Successful run with cached weights, through adapter export | 179.47 s |
| Largest observed GPU memory use | 44.56 GiB |
| Creation through termination confirmation | 17 min 38 s |
| Whole node, December 30 | $11.36/hour |

**How the costs add up.** The [rental record](../results/raw/a100-sxm4/gpu_8x_A100_SXM4/lora70b-bf16/rental-estimate.json) covers 1,058 seconds. At $11.36 per hour that gives 1,058 × $11.36 / 3,600 ≈ $3.34. The 118.29 seconds of training account for $0.37 of that total. The remaining $2.97 covers time outside the training loop, including setup and retries. Billing granularity and the final invoice were unavailable. The last run reused the downloaded weights and dependencies. Its timing excludes a failed DeepSpeed setup and a failed backward pass. Both attempts count toward the full rental estimate. The raw report's cold_job_seconds field measures the successful runner invocation with that warm cache.

## Workload

We used [DeepSeek-R1-Distill-Llama-70B](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Llama-70B/tree/b1c0b44b4369b597ad119a196caf79a9c40e141e) with [GSM8K](https://huggingface.co/datasets/openai/gsm8k/tree/740312add88f781978c0658806c59bc2815b9866/main). Each GPU took one example per update. We used the first 512 examples fitting 512 tokens apiece, right-padded them, and computed loss on answer tokens and EOS. In total, the run processed 85,481 nonpadding tokens. The saved adapter contains 32,768,000 BF16 parameters across 80 layers. We verified its [checksum](../results/raw/a100-sxm4/gpu_8x_A100_SXM4/lora70b-bf16/adapter.sha256) locally and kept the weights private. We did not evaluate held-out accuracy.

The setup used BF16, ZeRO-3, rank-16 adapters on query and value projections, alpha 32 and AdamW at 0.0002. PyTorch 2.6.0+cu124, DeepSpeed 0.16.7, Transformers 4.51.3 and PEFT 0.15.2 were pinned. The image lacked nvcc, so the setup installed NVIDIA's 12.4.131 compiler. We disabled activation checkpointing after tensor metadata changed during recomputation on the first backward pass.

## Device memory

The [NVLink topology](../results/raw/a100-sxm4/gpu_8x_A100_SXM4/lora70b-bf16/topology.txt) shows NV12 for each of the 28 GPU pairs. We did not isolate the performance effect of NVLink.

Memory was sampled every 500 ms with nvidia-smi, in GiB. Brief peaks between samples can be higher.

| GPU | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Peak | 44.56 | 42.91 | 43.71 | 42.63 | 42.79 | 42.63 | 42.63 | 42.35 |

[Runner and setup](../scripts/a100-sxm4/training/README.md) · [Raw metrics and pinned versions](../results/raw/a100-sxm4/gpu_8x_A100_SXM4/lora70b-bf16/)

Run `python3 -B scripts/a100-sxm4/verify_results.py` from the repository root to check the metrics offline.

<!-- benchmark-footer:start -->
## Reproduce the setup

Choose **8 × A100 SXM4 (80 GB each, 640 GB total)**, SKU `gpu_8x_A100_SXM4`, and Ubuntu Server 24.04. The whole node was $11.36/hour at capture and at the inventory check on December 30, 2026. Verify price and capacity before confirming a rental.

No verified link preselects this SKU and model. [Open Massed Compute — choose a configuration manually.](https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=a100-sxm4-lora-footer) Opening the link starts no rental. If the eight-card option is unavailable, check again later.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&amp;utm_campaign=gpu-benchmark&amp;utm_content=a100-sxm4-lora-footer">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
