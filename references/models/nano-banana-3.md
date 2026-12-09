# Google Nano Banana 3 (canonical model ID `nano-banana-3`)

**Underlying model:** `gemini-nano-banana-3` (GA since 2026-12-08, no preview id, no shutdown date)

**Hosting providers:**

- `gemini-direct` - slug `gemini-nano-banana-3`, via Google AI Studio API (primary)
- `replicate` - slug `google/nano-banana-3` (fallback, fewer features)

**Registry entry:** `scripts/registry/models.json` → `models.nano-banana-3`. It is the image `family_defaults` entry since v4.12.0 (it replaced [Nano Banana 2.1](nano-banana-2.1.md), which stays selectable at the same price).

## Capabilities

On the Gemini direct path, all verified live on 2026-12-09:

- Text-to-image and image editing, up to 14 reference images (up to 4 characters, up to 10 objects)
- All 14 aspect ratios, including 1:4, 4:1, 1:8, 8:1
- Resolutions 1K, 2K, 4K, 8K, or an exact `WIDTHxHEIGHT` (shape within 1:8 to 8:1, at most 4096 patches of 32x32 px, each side rounded up (the 2K tier)). No 512
- Transparent backgrounds: `imageConfig.background` `TRANSPARENT` returns an RGBA PNG
- PNG output: `responseFormat.image.mimeType` `IMAGE_PNG`
- Upscale task (`UPSCALE`): 1 to 14 images, images only, to 2K, 4K or 8K
- Layered SVG task (`SVG_LAYERING`): an editable SVG with named groups, plus a PNG preview. For flat artwork, not photos
- Hard mask editing: `imageMetadata.referenceType` `BASE_IMAGE` and `MASK`
- Prompt-driven cutouts (one or several objects) and layer decomposition
- Depth, segmentation and surface-normal maps by prompt
- Thinking levels `minimal`, `medium` (default), `high`. `low` is a free HTTP 400
- Google Search grounding
- One call can return several images when the prompt asks for them. `candidateCount: 2` is a free HTTP 400

Video input is documented by Google and not tested.

## Replicate (`google/nano-banana-3`)

Published 2026-12-08. The schema exposes only `prompt`, `image_input`, `aspect_ratio` (10 ratios plus `match_input_image`), `resolution` (1K, 2K, 4K, 8K), `transparent_background`, `thinking_level` (`high` or `minimal`) and `output_format` (`jpg` or `png`). No layers, SVG, masks, upscale, exact sizes, search grounding or 1:4 to 8:1 ratios. Output is a single URL. A transparent 1K image took 11 s. See `skills/create-image/references/replicate.md`.

## Pricing (checked 2026-12-09)

- **Gemini direct:** $0.0336 (1K) / $0.0504 (2K) / $0.113 (4K) / $0.3402 (8K) per image. Batch is half. Input $1.50 per million tokens, text and thinking output $7.50 per million. No free tier.
- **Replicate:** $0.0336 / $0.0504 / $0.1134 / $0.3402 per output image.
- **Exact sizes** are billed by area: up to 1.1 MP is 1K, above that 2K. Google rejects an exact size over the 2K budget, so the 4K and 8K tiers apply only to named sizes.
- Every returned image is billed (layers, multi-object cutouts, sets).

## Measured behavior

- 8K at 16:9 returned 10880x6120 on Google in 45 s (a 37.5 MB JPEG, $0.34). Replicate gives 8192x4608 for the same request, so never hard-code pixel sizes across hosts.
- Layer split at 1K took 20 s and billed 3 images. The stack matched the original to a mean absolute difference of 7.7 of 255. Cast shadows are not separated.
- A 2K request with a reference image returns a full 2K-tier image.
- With no aspect ratio, the model keeps the input's shape for small edits but may change it for scene changes.
- Timing against Seedream in the blind test: identity edits 16 to 32 s (Seedream 5 Pro 84 to 94 s), matching sets 50 to 69 s (Seedream 5 Lite 85 to 159 s).

## Blind test against Seedream 5 (2026-12-09)

Ten comparisons judged blind by one person: Nano Banana 3 won 7, Seedream 1, ties 2. It won both studio headshots and the woman on stage against Seedream 5 Pro, and all four matching sets against Seedream 5 Lite. It stays the default and the first choice for identity edits and matching sets. Seedream is the second opinion; see [seedream-5-pro.md](seedream-5-pro.md) and [seedream-5-lite.md](seedream-5-lite.md).

## Request shape

The plugin uses `generateContent`, not Google's newer Interactions API (`POST /v1beta/interactions`). Every feature above works on `generateContent`. Client timeout is 600 s, because Google asks for 300 s or more for layer splits and for 4K or 8K at high thinking.

## Prompt engineering

Same system as earlier Nano Banana models, plus the transparency, cutout, layer, mask and edit rules in `skills/create-image/references/prompt-engineering.md` (section "Transparency, Cutouts, Layers, Masks and Edits").

## Authoritative sources

- https://ai.google.dev/gemini-api/docs/image-generation - sizes, tasks, thinking levels (pinned as `dev-docs/nano-banana-3-image-generation-guide.md`)
- https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-3 - model card and pricing
- https://replicate.com/google/nano-banana-3 - Replicate inputs and pricing (pinned as `dev-docs/google-nano-banana-3-llms.md`)
- `docs/dev-notes/2026-12-09-nano-banana-3-and-seedream-5-findings.md` - every live probe and its result
