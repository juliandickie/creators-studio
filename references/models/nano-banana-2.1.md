# Google Nano Banana 2.1 (canonical model ID: `nano-banana-2.1`)

**Underlying model:** `gemini-nano-banana-2.1` (GA, released 2026-10-06, no shutdown date)

**Hosting providers:**

- `gemini-direct` - slug `gemini-nano-banana-2.1`, via Google AI Studio API (primary)
- `replicate` - slug `google/nano-banana-2.1` (fallback)

**Registry entry:** `scripts/registry/models.json` → `models.nano-banana-2.1`. It was the image `family_defaults` entry from v4.11.0. **Since v4.12.0 it is no longer the default**: [Nano Banana 3](nano-banana-3.md) is. 2.1 stays registered and selectable at the same price (`--model gemini-nano-banana-2.1`, or `google/nano-banana-2.1` on Replicate). It rejects transparency, 8K, exact sizes, masks, upscale and SVG with a free HTTP 400.

## Why it replaced Nano Banana 2

Google shut down `gemini-3.1-flash-image-preview` on 2026-06-25 and names `gemini-nano-banana-2.1` as its replacement. 2.1 is also about half the price of Nano Banana 2 and improves text rendering, infographic layout and multi-turn character consistency.

## Capabilities

- Text-to-image generation
- Image-to-image editing, up to 14 reference images (up to 4 characters, up to 10 objects)
- Google Web and Image Search grounding
- 14 supported aspect ratios, including 1:4, 4:1, 1:8, 8:1
- Resolutions: 1K, 2K, 4K. **No 512.** The Gemini API answers a 512 request with HTTP 400 "Image size 512 is not supported for this model"
- Thinking levels: `minimal`, `medium` (default), `high`

## Pricing (checked 2026-12-07)

- **Gemini direct:** $0.0336 (1K) / $0.0504 (2K) / $0.113 (4K) per image. No free tier.
- **Replicate:** $0.0336 (1K) / $0.0504 (2K) / $0.1134 (4K) per output image.

## Request shape

The plugin's existing `generateContent` body works unchanged: `generationConfig.responseModalities` plus `generationConfig.imageConfig.{aspectRatio, imageSize}`. Google's guide now shows the newer Interactions API (`response_format.image_size`), but `generateContent` is still listed as a supported method for this model.

Verified live on 2026-12-07: `generate.py` with the default model, 2K, 4:3 returned a 2400x1792 image with correctly spelled product text. The API returns JPEG bytes.

## Prompt engineering

Same system as Nano Banana 2. See `skills/create-image/references/prompt-engineering.md` and `references/models/nano-banana-2.md` for the key rules.

## Authoritative sources

- https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-2.1 - model card and pricing
- https://ai.google.dev/gemini-api/docs/image-generation - sizes, ratios, thinking levels
- https://ai.google.dev/gemini-api/docs/deprecations - Nano Banana shutdown dates
- https://replicate.com/google/nano-banana-2.1 - Replicate inputs and pricing
