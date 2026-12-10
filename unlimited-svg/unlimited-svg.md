# Unlimited-SVG GPU Benchmark

### Last Edit Date:
MC - 2026.12.10

## Purpose
Live Massed Compute image-to-SVG bench for [baidu/Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG) (MIT). One picture goes in. An editable SVG comes out. The weights are a 3.3B BF16 model (about 6.6 GiB on GPU before the draw starts).

## Technique
Transformers `4.46.3` and torch `2.6.0+cu124`, attention `eager`, Hub revision `b639846504cd82058351bd2db65da17c4a848b6c`. The process stays up with the weights loaded. Each call pads the image onto a gray 2048×2048 canvas, then greedy-decodes (`max_new_tokens` 8192, `no_repeat_ngram_size` 35). The clock is wall time for that call. It stops on a finished `</svg>`, or when the same path tag repeats three times. There is no separate warmup pass and no prefix cache. NVIDIA driver 595.91.07. CUDA reported by `nvidia-smi` is 13.2. The wheel is cu124.

## Results

| SKU | $/hr | Input | Calls | Mean latency (s) | SVGs/s | SVG bytes | Paths | Peak VRAM (GiB) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `gpu_1x_a6000` | 0.57 | 800×600 diagram | 3 | 7.66 | 0.131 | 495 | 4 | 13.51 |
| `gpu_1x_a6000` | 0.57 | 900×700 scene | 1 | 8.34 | 0.120 | 520 | 5 | 13.51 |
| `gpu_1x_a6000` | 0.57 | 640×640 raster | 1 | 371.36 | 0.003 | 22529 | 246 | 13.51 |

The diagram times are 8.25 s, 7.16 s, and 7.57 s. The mean is 7.66 s. SVGs/s is `1 / mean seconds`. Peak VRAM is the max `nvidia-smi` memory.used sample, 13838 MiB / 1024 = 13.51 GiB. `$/hr` is the live list rate on 2026-12-10.

### Screenshot

Diagram still from the first of the three calls. Red circle, blue square, black line on white. The burned-in line is the three-call mean and the raw MiB sample.

**gpu_1x_a6000** — RTX A6000 48GB — $0.57/hr · mean **7.66** s · 495 bytes · 4 paths

![1xA6000 image to SVG](./images/1xA6000-transformers-showcase.png)

## Conclusion

A flat diagram costs **$0.00121** on the A6000 (`7.66 / 3600 × $0.57`). The scene, one call at 8.34 s, costs **$0.00132**. The 640×640 raster costs **$0.0588** and takes **48.5×** the diagram mean. Same weights, same card, same peak of 13.51 GiB. The bill follows how long the SVG is, not how many GPUs you rent.

During the live `nvidia-smi` sample the card was at 13% utilization and 96 W of a 300 W cap, with 13838 MiB in use. This single-image decode did not fill the A6000.

## Notes
- Idle weights sat at 6762 MiB (6.60 GiB) before a draw. The timed calls start from that resident process.
- 24GB cards (`gpu_1x_a5000`, `gpu_1x_A30`) had no capacity on 2026-12-10, so they were not launched. Peak use was 13.51 GiB. Whether a 24GB card holds this model is untested.
- L40, L40S, A100, and RTX PRO 6000 Blackwell were not launched. The A6000 was the least expensive in-stock GPU that day at $0.57/hr.
- The 640×640 row is one raster from the same day and the same runner. Its source image is not in the repo. The diagram and scene SVGs are.
- `results/raw/unlimited-svg/gpu_1x_a6000/nvidia-smi.txt` was taken while a diagram call was on the GPU (13838 MiB, 13% util).
- Numbers from live Massed runs 2026-12-10.

---

<p align="center">
  <a href="https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>

<p align="center">
  <strong><a href="https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark">LAUNCH GPU OR CPU INSTANCE</a></strong>
</p>

> **Pricing note:** Listed `$/hr` rates are point-in-time from the capture date. Confirm live pricing in the marketplace before you launch — rates can change. Pay only for the hours you use.
