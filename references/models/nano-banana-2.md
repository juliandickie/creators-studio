# Google Nano Banana 2 (canonical model ID: `nano-banana-2`)

**Underlying model:** `gemini-3.1-flash-image` (GA). The `gemini-3.1-flash-image-preview` id was shut down by Google on 2026-06-25.

**Not the default since v4.11.0.** The image default is `nano-banana-3` since v4.12.0 (`nano-banana-2.1` from v4.11.0; see `references/models/nano-banana-3.md`), which is about half the price. Keep this entry for `512` output, the one size they lack.

**Hosting providers:**

- `gemini-direct` - slug `gemini-3.1-flash-image`, via Google AI Studio API
- `replicate` - slug `google/nano-banana-2`

**Registry entry:** `scripts/registry/models.json` → `models.nano-banana-2`

## Capabilities

- Text-to-image generation
- Image-to-image editing with reference images
- Multilingual prompts (narrative understanding - prose beats keyword lists)
- 14 supported aspect ratios
- Resolutions: 512, 1K, 2K, 4K (Gemini direct); 1K, 2K, 4K on Replicate

## Pricing

Checked 2026-12-07 on Google's and Replicate's model pages. The earlier registry rates were far too low.

- **Gemini direct:** `by_resolution` - $0.045 (512) / $0.067 (1K) / $0.101 (2K) / $0.151 (4K) per image. No free tier
- **Replicate:** `by_resolution` - $0.067 (1K) / $0.101 (2K) / $0.151 (4K) per image

## Prompt engineering

**Full prompt system lives at `skills/create-image/references/prompt-engineering.md`** - 5-component formula, 11 domain modes, PEEL strategy, brand guide integration. All prompt engineering applies to this model whether served via Gemini direct or Replicate.

Key rules (from the official Google guide at `dev-docs/nano-banana-image-generation.md`):

- **Describe the scene, don't list keywords.** Gemini 3.1's strength is narrative understanding.
- **Don't name publication formats** (`"Vanity Fair magazine cover style"`) - the model renders a literal magazine cover with masthead typography.
- **Never mention "logo" in Presentation mode prompts** - produces unwanted logo artifacts. Say "clean negative space" instead.
- The old "banned keywords" list (`"8K"`, `"masterpiece"`, `"ultra-realistic"`) is useless on Gemini 3.1 but not harmful.

## Critical API parameter rules

- `imageSize` values UPPERCASE on Gemini: `"1K"`, `"2K"`, `"4K"` (lowercase fails silently)
- ONE image per API call (no batch parameter)
- `responseModalities` MUST include `"IMAGE"` or the API returns text only
- No negative prompt parameter - use semantic reframing in the prompt

## Canonical constraints (in registry)

- `aspect_ratio` ∈ {`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`, `1:4`, `4:1`, `1:8`, `8:1`}
- `resolutions` ∈ {`512`, `1K`, `2K`, `4K`}

## Authoritative sources

- `dev-docs/nano-banana-image-generation.md` - Google's official Gemini 3.1 Flash Image prompting guide
- `dev-docs/google-nano-banana-2-llms.md` - Replicate model card
