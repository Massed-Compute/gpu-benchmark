# {{MODEL_NAME}} GPU Benchmark

### Last Edit Date:
MC - {{EDIT_DATE}}

## Purpose

{{WORKLOAD_AND_QUESTION}}

## Technique

{{PINNED_MODEL_REVISION_ENGINE_QUANTIZATION_AND_RUN_PARAMETERS}}

## Results

{{SUSTAINED_RESULTS_WITH_RAW_EVIDENCE_AND_CAPTURE_DATE_COST_BASIS}}

## Conclusion

{{WHAT_THE_MEASUREMENTS_SUPPORT_AND_THEIR_LIMITATIONS}}

<!-- Authoring instructions: follow ../docs/benchmark-footer.md. Replace every
placeholder and remove this comment before publishing. Duplicate configuration
rows as needed. Default to manual setup until the exact launch destination has
passed both signed-out and signed-in checks. Never invent a launch URL. -->

<!-- benchmark-footer:start -->
## Run this benchmark configuration

**Model:** `{{MODEL_ID}}` · **Revision:** `{{IMMUTABLE_REVISION}}`

**Weights / quantization:** {{WEIGHT_PRECISION}} · **KV cache:** {{KV_PRECISION}}

**Engine:** {{PINNED_ENGINE_VERSION}}

**Tested workload:** {{INPUT_TOKENS}} input + {{OUTPUT_TOKENS}} output tokens; {{CONCURRENCY}} concurrent requests. **Configured context limit:** {{MAX_MODEL_LEN}} tokens. A configured limit is not a benchmark at that length.

| GPU configuration | Exact SKU | VRAM per GPU / total | Capture rate ({{CAPTURE_DATE}}) | List rate checked {{PRICE_CHECK_DATE}} |
|---|---|---|---:|---:|
| {{GPU_COUNT}} × {{GPU_NAME}} | `{{SKU}}` | {{VRAM_PER_GPU}} / {{VRAM_TOTAL}} GB | ${{CAPTURE_RATE}}/hour | ${{CURRENT_RATE}}/hour |

Prices are USD for the whole configuration. Benchmark cost calculations use the capture rate. The newer rate is a dated quote, not a live price or a reservation; confirm current price and capacity in the marketplace.

**Setup:** {{VERIFIED_RECIPE_OR_EXPLICIT_MANUAL_SETUP_REASON}}

{{DESCRIPTIVE_CTA_USING_THE_EXACT_VERIFIED_DESTINATION}}

If the exact configuration is unavailable, check again later or choose another configuration manually. Results above do not establish performance on a different GPU or recipe. Review the applicable billing confirmation before launching; opening this link does not launch a VM.

---

<p align="center">
  <a href="{{SAME_CTA_DESTINATION_HTML_ESCAPED}}">
    <img src="../shared-images/logo-horizontal-on-light.png" alt="Massed Compute" height="56"/>
  </a>
</p>
<!-- benchmark-footer:end -->
