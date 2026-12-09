# Gemini image API findings, 2026-12-07

**Correction (2026-12-09):** PNG output is possible through `generationConfig.responseFormat.image.mimeType: IMAGE_PNG`. The "Output format" finding below only covers fields inside `imageConfig`. See [2026-12-09-nano-banana-3-and-seedream-5-findings.md](2026-12-09-nano-banana-3-and-seedream-5-findings.md).

Live probes against the Gemini API (`generativelanguage.googleapis.com/v1beta`, `generateContent`) and Replicate while moving the plugin to Nano Banana 2.1 (v4.11.0 and v4.11.1). Each finding says how it was tested. A 400 for an unknown field or bad value costs nothing. An accepted image request costs one image.

## Models

**gemini-3.1-flash-image-preview:** Google lists it as shut down on 2026-06-25, but a 1K request still returned an image on 2026-12-07. It can stop at any time.

**gemini-nano-banana-2.1:** the `generateContent` body is unchanged: `generationConfig.responseModalities` plus `imageConfig.{aspectRatio, imageSize}`. A 2K, 4:3 request returned 2400x1792, matching Google's size table.

**512 on 2.1:** HTTP 400, "Image size 512 is not supported for this model". Only `gemini-3.1-flash-image` has 512.

**Thinking `low` on 2.1:** HTTP 400, "Thinking level LOW is not supported for this model". It accepts `minimal`, `medium` and `high`.

**Text-only from an image model:** 2.1 ignores `responseModalities: ["TEXT"]` and returns an image, billed as one. Use a text model such as `gemini-4-neon` to describe an image.

## Request and response shape

**Output format:** the API returns JPEG bytes (`mimeType: image/jpeg`). `imageConfig` has no field to ask for PNG: `imageOutputOptions`, `outputMimeType` and `mimeType` were each rejected with HTTP 400 "Unknown name".

**Thought signatures:** image parts in the reply carry a `thoughtSignature`. For multi-turn editing, send the model's whole reply back verbatim in the history.

**Unknown fields:** fields placed directly under `generationConfig` (`imageSizeOptions`, `aspectRatio`) are rejected with HTTP 400 "Unknown name". This is why `abtester.py` failed on every call before v4.11.0.

**Large requests:** a 28.6 MB request (8 inline copies of a 2.7 MB JPEG) was accepted. A 5-reference request combined all five objects in one scene.

**Mislabelled inputs:** JPEG files with a `.png` name, sent as `image/png`, were accepted as reference images.

**API key:** sending the key in the `x-goog-api-key` header works, so keep it out of URLs.

## Replicate

**Output shape:** `google/nano-banana-2.1` returned `output` as a one-item list of URLs, where the model page shows a string.

**Inputs:** it accepts `resolution` 1K, 2K or 4K (no 512), `image_input` up to 14, `aspect_ratio`, `output_format` jpg or png, `google_search` and `image_search`.

**Price:** $0.0336, $0.0504 or $0.1134 per output image at 1K, 2K or 4K. `google/nano-banana-2` costs $0.067, $0.101 or $0.151.

## Claude Code

**Root `.mcp.json`:** Claude Code reads it as the project's own MCP config, for any session opened in that folder or below it, including worktrees under the main checkout. A plugin that registers its server there gets a second, broken copy in its own repo (`Missing environment variables: CLAUDE_PLUGIN_ROOT`). Register plugin servers in `.claude-plugin/plugin.json` under `mcpServers` instead. `claude plugin validate .` lists them there.

**`claude --plugin-dir <path> mcp list`:** shows which copy of a plugin server is resolved. Run it from a folder outside the repo to avoid picking up project config.

## Third-party MCP servers read for lessons (not adopted)

**@ycse/nanobanana-mcp 1.1.1:** hard-codes `gemini-3.1-flash-image-preview` and `gemini-3-pro-image-preview`. It silently replaces any other `NANOBANANA_MODEL` value, and `set_model` only takes `flash` or `pro`.

**@fjacquet/nano-banana-mcp 3.3.0:**
- **Worth copying:** it names files by `mimeType` and checks paths against a sandbox.
- **Weaknesses:** it hard-codes a model enum, has no retries, and passes the key through a tool call.

**@kindlmann/nano-banana-mcp 2.1.0:**
- **Worth copying:** env-overridable model ids, retries that honour Retry-After, and magic-byte sniffing.
- **Weaknesses:** it uses the Interactions API, needs the `sharp` native dependency, and silently coerces unknown ratios.
