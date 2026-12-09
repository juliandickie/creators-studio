# Replicate Backend Reference -- image models

> Alternative backend for image generation when MCP is unavailable or
> for users who prefer Replicate's simpler authentication.
>
> Default model: `google/nano-banana-3` (since v4.12.0; `google/nano-banana-2.1` before).
> Three more models are registered and selectable with `--model`:
> `google/nano-banana-2.1`, `bytedance/seedream-5-lite`, `bytedance/seedream-5-pro`.
> Input names and allowed values were read from each model's Replicate schema on 2026-12-09.

## The four models

| Model | Resolutions | Reference images | Extra flags | Output | Price per output image |
|-------|------------|------------------|-------------|--------|------------------------|
| `google/nano-banana-3` (default) | 1K, 2K, 4K, 8K | up to 14 | `--transparent`, `--thinking minimal\|high` | one URL | $0.0336 / $0.0504 / $0.1134 / $0.3402 |
| `google/nano-banana-2.1` | 1K, 2K, 4K | up to 14 | `--google-search`, `--image-search` | one URL | $0.0336 / $0.0504 / $0.1134 |
| `bytedance/seedream-5-lite` | 2K, 3K | up to 14 | `--max-images 1-15` | list of URLs | $0.035 flat |
| `bytedance/seedream-5-pro` | 1K, 2K | up to 10 | none wired | list of URLs | $0.045 (1K), $0.09 (2K) |

One table-driven `run()` in `replicate_generate.py` builds the request for all four.
`replicate_edit.py` is a thin wrapper that puts the edited image first in `image_input`.
A flag the chosen model does not support fails before any paid call (for example
`--transparent` on Seedream).

## What Replicate's Nano Banana 3 cannot do

Replicate exposes only `prompt`, `image_input`, `aspect_ratio`, `resolution`,
`transparent_background`, `thinking_level` and `output_format`. It has no layers, SVG
task, hard masks, upscale task, exact `WIDTHxHEIGHT` sizes or search grounding, and no
1:4, 4:1, 1:8 or 8:1 ratios (10 ratios plus `match_input_image`). Thinking is `high`
or `minimal`, not `medium`. For any of those, use the Gemini path
(`generate.py`, `edit.py` or the MCP tools). `transparent_background` also removes the
background of an input image, so it works for cutouts of one subject. For several
objects or layers, use Gemini.

An 8K 16:9 request returned 8192x4608 on Replicate and 10880x6120 on Google, so never
hard-code pixel sizes across hosts.

## When to use Replicate

| Scenario | Recommended Backend |
|----------|-------------------|
| MCP server configured and working | MCP (primary) |
| MCP unavailable, have Google AI key | Direct Gemini API |
| MCP unavailable, have Replicate token | Replicate |
| Simpler auth needed (no Google Cloud) | Replicate |
| Need webhook/async processing | Replicate |
| User asks for Seedream, or wants a second take | Replicate, Seedream |

## When to choose Seedream

Nano Banana 3 stays first. In a blind test on 2026-12-09 (10 comparisons, one judge)
Nano Banana 3 won 7, Seedream 1 and 2 tied, and Nano Banana 3 was about 4 times faster on identity edits and about 2 times on sets.
Seedream 5 Pro took identity edits (84 to 94 s against 16 to 32 s). Seedream 5 Lite took
matching sets (85 to 159 s against 50 to 69 s). Nano Banana 3 also makes sets: ask for
"N separate images, one per scene" and it returns all of them in one call.

Use Seedream as the second opinion when:

- the user asks for it, or asks for a second take;
- Nano Banana 3 refuses a brief, or misses it twice.

Use `bytedance/seedream-5-pro` for an edit that must keep a person. Use
`bytedance/seedream-5-lite` for a matching set (storyboard, character sheet, campaign).
The test settles the default, not every edge case. It did not compare Seedream 5 Lite's
example-based editing or Seedream 5 Pro's layer decomposition.

Seedream 5 Pro has a layer decomposition mode, but Replicate returns only the layer URLs.
Each layer's position, stacking order and name are lost, so a stack cannot be rebuilt.
It is not wired into the plugin. Use `split_layers` for layers.

## Authentication

Set the `REPLICATE_API_TOKEN` environment variable:
```bash
export REPLICATE_API_TOKEN="r8_your_token_here"
```

Or store in `~/.creators-studio/config.json`:
```json
{"replicate_api_token": "r8_your_token_here"}
```

Get a token at: https://replicate.com/account/api-tokens

## Input parameters (what the scripts send)

| Plugin flag | Replicate input | Notes |
|-------------|-----------------|-------|
| `--prompt` | `prompt` | Required |
| `--image-input` / `--image` (repeatable) | `image_input` | Data URIs; at most 14 (Seedream 5 Pro: 10) |
| `--aspect-ratio` | `aspect_ratio` | Per model, plus `match_input_image`. Generate default `1:1`, edit default `match_input_image` |
| `--resolution` | `resolution` (Google) or `size` (Seedream) | Default `2K` |
| `--output-format` | `output_format` | `png` (default) or `jpg`; the script spells JPEG the way each model wants (`jpg` or `jpeg`) |
| `--transparent` | `transparent_background` | Nano Banana 3. Output is always PNG |
| `--thinking` | `thinking_level` | Nano Banana 3: `minimal` or `high` |
| `--max-images` | `sequential_image_generation: auto`, `max_images` | Seedream 5 Lite; input plus output images cannot exceed 15 |
| `--google-search`, `--image-search` | `google_search`, `image_search` | Nano Banana 2.1 only |

Ratios: Nano Banana 3 takes `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`,
`16:9`, `21:9`. Nano Banana 2.1 adds `1:4`, `4:1`, `1:8`, `8:1`. Seedream takes `1:1`,
`4:3`, `3:4`, `16:9`, `9:16`, `3:2`, `2:3`, `21:9`.

## Output

- **Type:** a URL string (Nano Banana) or a list of URLs (Seedream). The scripts save every
  URL and name each file by its real format. `path` is the first file, `paths` lists all.
- **Expiration:** Replicate keeps the files only about an hour; the scripts download at once.
- **Timeouts:** the scripts poll for up to 600 s. Seedream sets took up to 160 s.
- **Watermark:** SynthID invisible watermark on Google model outputs.

## CLI Usage

**Generate:**
```bash
python3 scripts/replicate_generate.py --prompt "a sunset over mountains" --aspect-ratio "16:9" --resolution "2K"
```

**Transparent asset:**
```bash
python3 scripts/replicate_generate.py --prompt "a crystal goblet, semi-transparent" --transparent
```

**Edit:**
```bash
python3 scripts/replicate_edit.py --image path/to/photo.png --prompt "Change only the sweater to deep green. Keep everything else exactly the same."
```

**Second opinion on an identity edit, and a matching set:**
```bash
python3 scripts/replicate_edit.py --model bytedance/seedream-5-pro --image photo.png --prompt "..."
python3 scripts/replicate_generate.py --model bytedance/seedream-5-lite --max-images 4 --prompt "..."
```

**With search grounding (Nano Banana 2.1):**
```bash
python3 scripts/replicate_generate.py --model google/nano-banana-2.1 --prompt "current weather in Tokyo as an infographic" --google-search
```

## Pricing

Billed per output image (checked 2026-12-09 on each model's Replicate page). See the table
above. A Seedream set bills every returned image. Log sets with
`cost_tracker.py log --count N`. The older `google/nano-banana-2` costs $0.067 / $0.101 /
$0.151 at 1K / 2K / 4K.

## Error Handling

| Error | Cause | Resolution |
|-------|-------|-----------|
| HTTP 422 | Invalid input parameters | Check prompt, aspect ratio, resolution values |
| HTTP 401 | Invalid API token | Verify REPLICATE_API_TOKEN |
| HTTP 429 | Rate limited | The script retries twice with backoff |
| Prediction `failed` | Model error or content filtered | Check error message, rephrase prompt |
| Prediction timeout | Model at capacity | Retry later or use direct Gemini API fallback |

## Differences from Direct Gemini API

| Feature | Replicate | Direct Gemini API |
|---------|-----------|-------------------|
| Auth | Bearer token (simple) | Google AI API key |
| Image output | URL (download needed) | Base64 inline |
| Search grounding | `google_search` boolean (2.1 only) | `googleSearch` tool config |
| Aspect ratio default | `match_input_image` | `1:1` |
| Output format | `png` or `jpg` | JPEG by default, PNG with `responseFormat` |
| `imageSize` param | `resolution` | `imageSize` (UPPERCASE required) |
| Layers, SVG, masks, upscale, exact sizes | Not available | Nano Banana 3 |
