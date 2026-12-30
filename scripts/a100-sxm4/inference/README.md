# Qwen inference on eight A100 SXM4 GPUs

The [December 30 measurements](../../../a100-sxm4/a100-sxm4.md) cover BF16 with prefix caching enabled. The [FP8 configuration](../../../a100-sxm4/FP8.md) failed during startup.

## Provenance and scope

The [reference PR](https://github.com/Massed-Compute/gpu-benchmark/pull/46) head was 141e7693841411fe3f0213fd03b96849652f7095. The startup script, recorded serve arguments and vLLM JSON at that commit determine the workload. The reference script's header says prefix caching is off, but neither it nor the recorded invocation passes an explicit override. Preserve that default and omit ignore-EOS. Record the resulting effective backend and cache behavior from logs before publication.

The reference captured 696.773277 sustained output tokens/s at concurrency 32, 713.3435 ms median TTFT and $3.492 per million output tokens at the October 27 rate of $8.76/h. These are historical 4× RTX PRO 6000 Blackwell figures. The original HF revision was unrecorded. Treat cross-platform results as indicative, with dates, hardware, topology and kernels disclosed.

The failed FP8 profile used TP4 with two pipeline stages to preserve reference tensor sharding. [Qwen's config](https://huggingface.co/Qwen/Qwen3-235B-A22B-FP8/blob/main/config.json) gives an expert width of 1536 and 128-wide quantization blocks. TP8 gives a 192-wide shard, a [known failure mode in some versions](https://github.com/vllm-project/vllm/issues/17569). TP4 gives 384. The pinned vLLM server uses the reference Triton MoE setting and FP8 KV. Ampere lacks native FP8 math. Weight-only kernels or a failed startup are possible, see [vLLM's FP8 notes](https://docs.vllm.ai/en/stable/features/quantization/fp8/). Never claim native FP8 or a specific fallback kernel without runtime evidence.

## Execution

Use an approved disposable 8× A100 SXM4 VM with Python 3.9+, GNU coreutils, working NVIDIA Docker and passwordless sudo for Docker if unprivileged. Reserve enough local storage for approximately 239 GB of FP8 weights (470 GB for the BF16 fallback), container layers and temporary files. Confirm inventory, the eight-VM cap and approved compute time independently. This runner never provisions or terminates a VM.

The runner checks the host for eight distinct 80 GB SXM4s with NVLink, then runs a small CUDA operation on each card inside the pinned image before starting the model download. A failed Docker, driver or device check is an infrastructure failure. Keep stdout and stderr for the entire runner in a private log outside the output directory so setup errors are preserved.

Copy run.py and validate.py to that VM. Use a fresh output directory under the appropriate SKU. Supply the measured hourly price for the whole VM and an integer minute limit short enough to leave time for copying and termination. The timer covers the runner after selecting the pinned revision, excluding cleanup and VM operations. Supervise the budget independently.

### Reproduce the successful BF16 run

Use `--fallback` to select the measured BF16 checkpoint with eight-way tensor parallelism and automatic KV cache dtype. Set `LIMIT` to the approved runner time in whole minutes, allowing additional time for verification and shutdown. Readiness took about 40 minutes on this run. Set `USD_PER_HOUR` to the confirmed whole-node price ($11.36 on December 30, 2026).

```bash
python3 -B run.py --fallback \
  --out "captures/gpu_8x_A100_SXM4/qwen235b-bf16-$(date -u +%Y%m%dT%H%M%SZ)" \
  --minutes "${LIMIT:?Set a runner time limit}" \
  --rate "${USD_PER_HOUR:?Set the whole-node hourly rate}"
```

Omitting `--fallback` selects the [failed FP8 configuration](../../../a100-sxm4/FP8.md). The two profiles use different weights and parallel layouts.

The [FP8 weights](https://huggingface.co/Qwen/Qwen3-235B-A22B-FP8/commit/39eb2b067ea6b8e3e1dd97d3cd0c7ffeaf3e1a35) and [BF16 weights](https://huggingface.co/Qwen/Qwen3-235B-A22B/commit/8efa61729e24bd65b1d152b5ab5409052aa80e65) are pinned separately for the model and its tokenizer. The runner records the selected SHA. A separate private server log sits alongside the capture directory. Check device topology, cache defaults, kernels and errors there. Keep the unredacted log private. Save the raw evidence off-box on success or failure, verify it locally, then terminate only the disposable benchmark VM according to the account's protection rules. An incomplete run has no DONE marker.

Use a separate fresh VM for each profile. Neither driver failures nor budget timeouts prove model incompatibility.

## Offline verification

Run `python3 -B scripts/a100-sxm4/verify_results.py` from the repository root to check the published A100 data. The commands below run the reference tests from this directory.

    python3 -B test_offline.py -v
    BENCH_REPO=/path/to/gpu-benchmark python3 -B test_offline.py -v

The first command uses the bundled reference-blackwell.json, containing the original c1/8/32 JSON objects and source hashes. The second command also verifies the original bytes in a checkout with the reference commit. Tests replay its three captured JSON files and check argument generation and bad-data rejection. No test starts Docker, provisions resources or produces A100 benchmark evidence.
