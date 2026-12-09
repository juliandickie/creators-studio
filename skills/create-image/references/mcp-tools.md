# MCP Tools Reference -- Creators Studio image server

> Server: `skills/create-image/scripts/mcp_server.py` (stdlib Python, stdio), registered
> as `image` in `.claude-plugin/plugin.json` (`mcpServers`). Claude Code shows its tools as
> `mcp__plugin_creators-studio_image__<tool>`.
>
> Since v4.11.0 it replaces the third-party `@ycse/nanobanana-mcp`. That package (1.1.1,
> the latest) hard-codes two model ids Google shut down on 2026-06-25 and cannot reach
> Nano Banana 2.1 or 3. Remove an old registration with `claude mcp remove nanobanana-mcp`.

The tools call the same code as `generate.py` and `edit.py`, so the server and the CLI
scripts share one request path, one default model (`gemini-nano-banana-3`, since v4.12.0;
`gemini-nano-banana-2.1` before) and one retry policy (HTTP 429, 500 and 503, three
attempts, 600 s client timeout). The `model` argument accepts any Gemini id: a retired id
returns Google's own error instead of being silently replaced. Transparency, 8K, exact
sizes, masks, upscale, SVG, cutouts and layers need Nano Banana 3; other models return a
free HTTP 400.

Shared parameter shapes:

- `resolution`: `1K`, `2K`, `4K`, `8K`, or exact pixels such as `1080x1350`. 8K and exact pixels need `gemini-nano-banana-3`. `512` works only on `gemini-3.1-flash-image`.
- `thinking`: `minimal`, `medium`, `high`. The model default is `medium`. Nano Banana 2 and 2 Lite take only `minimal` and `high`.
- `background`: `auto`, `transparent` or `opaque`. `transparent` returns an RGBA PNG.
- `output_format`: `png` or `jpeg`. The default is JPEG, or PNG when the background is transparent.

## Tools

### generate_image
New image from a prompt.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `prompt` | string | Yes | Narrative scene description |
| `aspect_ratio` | string | No | One of the 14 ratios. Default `1:1` |
| `resolution` | string | No | See above. Default `2K` |
| `model` | string | No | Default `gemini-nano-banana-3` |
| `reference_images` | string[] | No | Up to 14 absolute paths (up to 4 characters, 10 objects) |
| `thinking` | string | No | `minimal`, `medium`, `high` |
| `background` | string | No | `auto`, `transparent`, `opaque` (Nano Banana 3) |
| `output_format` | string | No | `png` or `jpeg` |
| `svg` | boolean | No | Layered, editable SVG (named groups, live text) plus a PNG preview. For logos, icons and flat graphics. On a photo it redraws the scene |

### edit_image
Edit an existing image with a text instruction. For iterative refinement, edit the latest result again.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `image_path` | string | Yes | Absolute path |
| `prompt` | string | Yes | What to change, and what to keep exactly the same |
| `model` | string | No | Default `gemini-nano-banana-3` |
| `reference_images` | string[] | No | Up to 13 extra images to draw from (a person, a product, a style) |
| `mask_path` | string | No | Binary PNG the size of the image: only white areas may change. Cover the whole object, shadow included |
| `aspect_ratio` | string | No | Leave out to let the model choose; it keeps the input's shape for small edits |
| `resolution` | string | No | As above. Leave out to let the model choose |
| `thinking` | string | No | `minimal`, `medium`, `high` |
| `background` | string | No | `transparent` keeps the alpha channel of an edited transparent PNG |
| `output_format` | string | No | `png` or `jpeg` |

### cutout_objects
Cut objects out of a photo onto transparent PNGs, one file per object, each centred and enlarged. Nano Banana 3.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `image_path` | string | Yes | Absolute path |
| `objects` | string[] | Yes | One entry per object, for example "the espresso cup with its saucer and steam". At least one |
| `resolution` | string | No | As above |
| `model` | string | No | Default `gemini-nano-banana-3` |

One object returns one file at the object's original position. Several objects return one file each, centred. Every returned file is billed. For a crowded scene, send the clean image plus a copy with a red box around the target (see `prompt-engineering.md`).

### split_layers
Split a photo or design into full-canvas PNG layers: layer 0 is the background with the named elements removed and filled in, then one transparent layer per element at its original position. Nano Banana 3.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `image_path` | string | Yes | Absolute path |
| `layers` | string[] | Yes | 1 to 5 foreground elements, front-most last |
| `resolution` | string | No | Leave out to match the input's shape, scaled to the 2K tier if larger, so the layers line up |
| `thinking` | string | No | Use `high` for dense layouts |
| `model` | string | No | Default `gemini-nano-banana-3` |

The reply holds the layers in stacking order in `paths`. Each layer is billed as an image. Cast shadows are not separated. Rebuild the stack with the recipes in `post-processing.md`.

### upscale_image
Upscale 1 to 14 images to 2K, 4K or 8K, keeping their composition. Images only, no prompt. Nano Banana 3.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `image_paths` | string[] | Yes | 1 to 14 absolute paths |
| `resolution` | string | No | `2K`, `4K` or `8K`. Default `4K` |
| `model` | string | No | Default `gemini-nano-banana-3` |

8K needs an input of at least the 2K tier, so upscale to 2K first.

### chat
Multi-turn image session (`/create-image chat`). Each call sends the whole session so far,
including the model's earlier replies with their `thoughtSignature` parts, which Gemini 3
image models need to keep characters and style consistent.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `message` | string | Yes | This turn's instruction |
| `session` | string | No | Conversation name. Default `default` |
| `reset` | boolean | No | Start the session over |
| `aspect_ratio`, `resolution`, `model` | string | No | As in `generate_image` |

Sessions live in the server process and are lost when Claude Code restarts it. Each turn
adds an image to the request, so reset or start a new session for an unrelated subject.

### describe_image
Text description of an image from a Gemini text model (default `gemini-4-neon`). Used by
`/create-image reverse` for Gemini's perspective. Image models always answer with an
image, so this tool does not use them.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `image_path` | string | Yes | Absolute path |
| `prompt` | string | Yes | What to ask |
| `model` | string | No | Default `gemini-4-neon` |

## Results and errors

Every tool returns JSON text. Image tools return `path` (the saved file, named by its real
format: `.jpg`, `.png` or `.svg`), `model` and the request settings, plus `paths` when several
files come back (layers, cutouts, SVG with its preview). Open every file to look at it.
Failures come back with `isError: true` and Google's message, for example a 404 for a
retired model id or a `blockReason` for a safety block.

## API key and output

The key comes from `GOOGLE_AI_API_KEY` / `GOOGLE_API_KEY`, else `google_ai_api_key` in
`~/.creators-studio/config.json` (written by `/create-image setup`). It is never passed
through a tool call. Images are saved to `~/Documents/creators_generated/`.

Every path a tool receives (`image_path`, `image_paths`, `mask_path`, `reference_images`) must be a JPEG, PNG, WebP or
GIF, checked by its first bytes. Paths come from Claude, so from any text Claude has read;
the check keeps other files from being uploaded to Google.

## ImageConfig Parameter Reference

| Parameter | Type | Valid values | Default | Critical notes |
|---|---|---|---|---|
| `aspect_ratio` | string | "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9", "1:4"*, "4:1"*, "1:8"*, "8:1"* | "1:1" | * = not on `gemini-2.5-flash-image` |
| `image_size` | string | "512"*, "1K", "2K"**, "4K"**, "8K"***, "WIDTHxHEIGHT"*** | "1K" | MUST be uppercase. * = `gemini-3.1-flash-image` only. ** = Nano Banana 3, 2.1 and 2, not Lite. *** = Nano Banana 3 only. `WIDTHxHEIGHT` is at most 4096 patches of 32x32 px, each side rounded up (the 2K tier), about 2048x2048; larger is a free 400 |
| `background` | string | "AUTO", "TRANSPARENT", "OPAQUE" | "AUTO" | Nano Banana 3 only |
| `task` | string | "UPSCALE", "SVG_LAYERING" | none | Nano Banana 3 only. Upscale takes images and no text |
| `person_generation` | string | "ALLOW_ALL", "ALLOW_ADULT", "ALLOW_NONE" | Varies | ALLOW_ALL restricted in EU/UK |

## ❌ Parameters That Do NOT Exist for Gemini Image Models

These are common copy-paste errors from Imagen or other model documentation.
Most are silently ignored; `candidateCount` above 1 is a free HTTP 400.

- `numberOfImages` / `n` / `sampleCount` -- Imagen-only; there is no batch parameter. To get several images, ask for them in the prompt ("4 separate images, one per scene").
- `negativePrompt` -- See prompt-engineering.md for the correct approach (semantic reframing).
- `output_mime_type` -- Not an `imageConfig` field. PNG output is `generationConfig.responseFormat.image.mimeType: IMAGE_PNG` (the `output_format` argument sets it).
- `candidate_count` -- `candidateCount: 2` is a free HTTP 400 ("Multiple candidates is not enabled for this model"). Ask for several images in the prompt instead; one call can return them all, and each is billed.
- `seed` -- Not supported for reproducible generation.

## Error Response Taxonomy

| Error type | Cause | Correct response |
|---|---|---|
| HTTP 429 | Rate limit | Exponential backoff. Limits depend on your billing tier (no free tier for current image models). |
| HTTP 400 FAILED_PRECONDITION | Billing not enabled | User must enable billing in Google AI Studio |
| `finishReason: "IMAGE_SAFETY"` | Content policy block | Apply safety rephrase from prompt-engineering.md, retry once |
| Empty `parts` in response | Wrong `response_modalities` | Must include "IMAGE" in responseModalities |
| `thought_signature` missing | Multi-turn editing on Gemini 3 | Preserve this field from previous response for edit continuity |
