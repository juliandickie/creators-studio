# MCP Tools Reference -- Creators Studio image server

> Server: `skills/create-image/scripts/mcp_server.py` (stdlib Python, stdio), registered
> as `image` in `.claude-plugin/plugin.json` (`mcpServers`). Claude Code shows its tools as
> `mcp__plugin_creators-studio_image__<tool>`.
>
> Since v4.11.0 it replaces the third-party `@ycse/nanobanana-mcp`. That package (1.1.1,
> the latest) hard-codes two model ids Google shut down on 2026-06-25 and cannot reach
> Nano Banana 2.1. Remove an old registration with `claude mcp remove nanobanana-mcp`.

The tools call the same code as `generate.py` and `edit.py`, so the server and the CLI
scripts share one request path, one default model (`gemini-nano-banana-2.1`) and one
retry policy (HTTP 429, 500 and 503, three attempts). The `model` argument accepts any
Gemini id: a retired id returns Google's own error instead of being silently replaced.

## Tools

### generate_image
New image from a prompt.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `prompt` | string | Yes | Narrative scene description |
| `aspect_ratio` | string | No | One of the 14 ratios. Default `1:1` |
| `resolution` | string | No | `1K`, `2K`, `4K`, or `512` (only `gemini-3.1-flash-image`). Default `2K` |
| `model` | string | No | Default `gemini-nano-banana-2.1` |
| `reference_images` | string[] | No | Up to 14 absolute paths (up to 4 characters, 10 objects) |
| `thinking` | string | No | `minimal`, `medium` (2.1 only), `high` |

### edit_image
Edit an existing image with a text instruction. For iterative refinement, edit the latest result again.

| Param | Type | Required | Notes |
|-------|------|----------|-------|
| `image_path` | string | Yes | Absolute path |
| `prompt` | string | Yes | What to change |
| `model` | string | No | Default `gemini-nano-banana-2.1` |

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
format, usually `.jpg`), `model` and the request settings; open the file to look at it.
Failures come back with `isError: true` and Google's message, for example a 404 for a
retired model id or a `blockReason` for a safety block.

## API key and output

The key comes from `GOOGLE_AI_API_KEY` / `GOOGLE_API_KEY`, else `google_ai_api_key` in
`~/.creators-studio/config.json` (written by `/create-image setup`). It is never passed
through a tool call. Images are saved to `~/Documents/creators_generated/`.

Every path a tool receives (`image_path`, `reference_images`) must be a JPEG, PNG, WebP or
GIF, checked by its first bytes. Paths come from Claude, so from any text Claude has read;
the check keeps other files from being uploaded to Google.

## ImageConfig Parameter Reference

| Parameter | Type | Valid values | Default | Critical notes |
|---|---|---|---|---|
| `aspect_ratio` | string | "1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9", "1:4"*, "4:1"*, "1:8"*, "8:1"* | "1:1" | * = not on `gemini-2.5-flash-image` |
| `image_size` | string | "512"*, "1K", "2K"**, "4K"** | "1K" | MUST be uppercase. * = `gemini-3.1-flash-image` only. ** = Nano Banana 2.1 and 2, not Lite |
| `person_generation` | string | "ALLOW_ALL", "ALLOW_ADULT", "ALLOW_NONE" | Varies | ALLOW_ALL restricted in EU/UK |

## ❌ Parameters That Do NOT Exist for Gemini Image Models

These are common copy-paste errors from Imagen or other model documentation.
Passing them will not cause errors -- they will be silently ignored.

- `numberOfImages` / `n` / `sampleCount` -- Gemini generates ONE image per call. These are Imagen-only. There is no batch parameter.
- `negativePrompt` -- See prompt-engineering.md for the correct approach (semantic reframing).
- `output_mime_type` -- Vertex AI only, not available in Gemini API.
- `candidate_count` -- Only 1 supported for image models.
- `seed` -- Not supported for reproducible generation.

## Error Response Taxonomy

| Error type | Cause | Correct response |
|---|---|---|
| HTTP 429 | Rate limit | Exponential backoff. Limits depend on your billing tier (no free tier for current image models). |
| HTTP 400 FAILED_PRECONDITION | Billing not enabled | User must enable billing in Google AI Studio |
| `finishReason: "IMAGE_SAFETY"` | Content policy block | Apply safety rephrase from prompt-engineering.md, retry once |
| Empty `parts` in response | Wrong `response_modalities` | Must include "IMAGE" in responseModalities |
| `thought_signature` missing | Multi-turn editing on Gemini 3 | Preserve this field from previous response for edit continuity |
