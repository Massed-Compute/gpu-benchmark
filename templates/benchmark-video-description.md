{{MODEL_NAME}} benchmark — {{MEASURED_RESULT_WITH_CONTEXT}}

Full benchmark: {{PUBLISHED_POST_URL}}
Model: {{MODEL_ID}}; revision: {{IMMUTABLE_REVISION}}
Weights / quantization: {{WEIGHT_PRECISION}}; KV cache: {{KV_PRECISION}}
Engine: {{PINNED_ENGINE_VERSION}}
Tested workload: {{INPUT_TOKENS}} input + {{OUTPUT_TOKENS}} output tokens; concurrency {{CONCURRENCY}}.
Configured context limit: {{MAX_MODEL_LEN}} tokens; not a test at that length.
GPU: {{GPU_COUNT}} × {{GPU_NAME}}; SKU {{SKU}}; {{VRAM_PER_GPU}} GB each / {{VRAM_TOTAL}} GB total.
USD per whole configuration: ${{CAPTURE_RATE}}/hour at capture ({{CAPTURE_DATE}}); ${{CURRENT_RATE}}/hour checked {{PRICE_CHECK_DATE}}. Confirm current price and capacity before launch.

{{SAME_SETUP_STATUS_AND_CTA_LABEL_AS_POST}}
{{SAME_DESTINATION_AS_POST_WITH_UTM_SOURCE_YOUTUBE_AND_VIDEO_UTM_CONTENT}}

If unavailable, check again later or select another configuration manually; the benchmark does not establish performance on a different GPU or recipe. Review applicable billing confirmation before launching. Opening the link does not launch a VM.

<!-- Draft only. Replace placeholders and remove this comment. Use the post destination with the video UTMs from
../docs/benchmark-footer.md; do not manufacture a video-specific deep
link. For multiple configurations/checkpoints, repeat their distinct metadata. -->
