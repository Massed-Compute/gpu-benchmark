# Benchmark footer authoring and verification

Use [the post template](../templates/benchmark-post.md) and [video description template](../templates/benchmark-video-description.md) for every new post. Existing migrations are recorded individually in [the audit](benchmark-footer-audit.csv).

## Required evidence

- Identify the exact marketplace SKU, GPU count, and advertised VRAM per GPU and total. Do not confuse system RAM with VRAM or use measured allocated memory as installed capacity.
- Name the checkpoint, immutable model revision, weight quantization, KV precision, and engine version. If a historical capture did not retain a revision, say **not recorded in the retained capture**. Do not replace it with today's model revision. Recover the original evidence or rerun before claiming an exact reproduction.
- State actual prompt/output lengths and concurrency separately from the configured maximum context. An 8,192-token limit does not prove an 8,192-token benchmark.
- Preserve capture-date rates in benchmark cost calculations. Add a separately dated current list quote from the owning service's `gpu_inventory_list`; prices cover the whole SKU in USD/hour. Recheck before publication. Never silently recompute historical tables with a new price.
- Keep different checkpoints and precisions separate. A generic vLLM recipe is not proof of support for a benchmark's model, engine, or GPU.

## Choose the CTA from verified capability

| State | Footer behavior |
|---|---|
| Exact supported GPU + model recipe, verified through authentication | Use the service-provided destination and a descriptive label such as “Launch [model/precision] on [count × GPU]”. Explain that billing confirmation remains required. |
| Missing or unsupported recipe, incomplete provenance, or unverified deep link | Say which part is missing. Link to the public homepage with “Open Massed Compute — choose a configuration manually.” Do not call it one-click or claim a preselection. |
| Exact SKU has no capacity | Say “Unavailable when checked [date]; check again later.” Do not silently change GPU, count, quantization, region, or recipe. |
| Pricing or capacity lookup failed | Say “Current price/capacity could not be verified.” Never reuse an old quote as a live one. |

For every destination, record its exact URL without credentials and capture evidence. The check depends on the link type:

- **Homepage fallback links:** open the URL signed out and confirm it lands on the public homepage with the UTM parameters still on the final URL, after any redirects. A redirect that drops the query string fails this check even if the page loads. No SKU or recipe confirmation applies, because the visitor chooses the configuration manually.
- **Exact launch links:** check signed out and signed in through the launch confirmation. Do not press the paid launch control. Confirm SKU, image/recipe, model, quantization, and price at confirmation. Only enable a one-click claim once those checks pass. An HTTP 200 or preserved URL alone is insufficient.

Keep the post's text CTA and logo destination on the exact same URL (HTML attributes escape `&` as `&amp;`; the decoded URL must match). Keep the companion video description on the same base destination and campaign, using the video UTM parameters below. A video description file is publication copy, not evidence that a video was uploaded or edited.

## Link and attribution scheme

Until an exact launch destination keeps the visitor's selection and campaign through sign-up, footers link to the public homepage, not a signed-in marketplace page.

- Post footer and logo: `https://massedcompute.com/?utm_source=github.com&utm_campaign=gpu-benchmark&utm_content=<post-slug>-footer`
- Video description: `https://massedcompute.com/?utm_source=youtube.com&utm_campaign=gpu-benchmark&utm_content=<post-slug>-video`

Keep `utm_campaign=gpu-benchmark` on every placement so reporting stays in one campaign, and use `utm_content` to tell posts and videos apart. Do not invent query parameters that preselect a GPU or recipe.
