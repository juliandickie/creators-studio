# Gemini direct API provider reference

**Purpose:** How the plugin talks directly to `generativelanguage.googleapis.com` for Nano Banana 3 image generation and editing (and Nano Banana 2.1, 2 and 2 Lite). Separate from Vertex AI (which is a different provider, used for VEO + Lyria pre-sub-project-B).

**Source files (current, pre-refactor):**

- `skills/create-image/scripts/generate.py` - text-to-image
- `skills/create-image/scripts/edit.py` - image-to-image editing
- `abtester.py`, `slides.py`, `social.py`, `brandbook.py` - batch scripts; they call `generate.post_gemini(raise_errors=True)` and record a `GeminiError` per failed image

**Refactor status:** In sub-project A, Gemini direct remains wired through the legacy scripts. A follow-up migrates these into `scripts/backends/_gemini_direct.py` implementing the `ProviderBackend` interface. The legacy code paths continue working unchanged until then.

## Authentication

- API key in the `x-goog-api-key` request header (`generate.post_gemini`)
- Stored at `~/.creators-studio/config.json` → `providers.gemini.api_key` (v4.2.0 schema)
- Migration shim reads legacy `google_api_key` too
- Get a key at <https://aistudio.google.com/apikey>

## Endpoints

- Generate: `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`
- Current default model: `gemini-nano-banana-3` (Nano Banana 3, since v4.12.0; `gemini-nano-banana-2.1` from v4.11.0 to v4.11.x, and still selectable). The old `gemini-3.1-flash-image-preview` was shut down by Google on 2026-06-25

## Critical parameter rules (carry-over from existing plugin constraints)

- `imageSize` values are UPPERCASE on the Gemini API: `"1K"`, `"2K"`, `"4K"`, `"8K"` (Nano Banana 3). Lowercase fails silently. Nano Banana 3 also takes an exact `"<width>x<height>"` string, at most 4096 patches of 32x32 px, each side rounded up (the 2K tier).
- No batch parameter: `candidateCount: 2` is a free HTTP 400. One call can still return several images when the prompt asks for them (sets, cutouts, layers); each is billed.
- v4.12.0 request fields, Nano Banana 3 only (other models return a free HTTP 400): `imageConfig.background` (`AUTO`, `TRANSPARENT`, `OPAQUE`), `imageConfig.task` (`UPSCALE`, `SVG_LAYERING`), `responseFormat.image.mimeType` (`IMAGE_PNG`, `IMAGE_JPEG`; not an `imageConfig` field), and `parts[].imageMetadata.referenceType` (`BASE_IMAGE`, `MASK`). `thinkingConfig.thinkingLevel` takes `MINIMAL`, `MEDIUM` or `HIGH` (not `LOW`).
- Client timeout is 600 s: Google asks for 300 s or more for layer splits and for 4K or 8K at high thinking.
- The plugin stays on `generateContent`. Google's guide now teaches only the Interactions API (`POST /v1beta/interactions`), but every feature above also works on `generateContent`.
- No negative prompt parameter. Use semantic reframing in the prompt instead.
- `responseModalities` MUST explicitly include `"IMAGE"` or the API returns text only.
- **Describe the scene, don't list keywords.** Gemini 3.1's strength is narrative understanding.
- **Don't name publication formats in prompts** ("Vanity Fair magazine cover") - the model renders a literal magazine cover.
- NEVER mention "logo" in Presentation mode prompts - generates unwanted logo artifacts. Say "clean negative space" instead.

See `skills/create-image/references/prompt-engineering.md` for the full prompt construction system.

## Fallback chain

Primary: the plugin's own image MCP server (`skills/create-image/scripts/mcp_server.py`, v4.11.0+, which calls `generate.py` and `edit.py`) → Direct Gemini API scripts → Replicate (`google/nano-banana-3` by default; also `google/nano-banana-2.1`, `bytedance/seedream-5-lite` and `bytedance/seedream-5-pro`). It replaced the third-party `@ycse/nanobanana-mcp`, which could only call shut-down model ids. See `skills/create-image/references/mcp-tools.md`.

This ordering survives the v4.2.0 refactor. Future `_gemini_direct.py` backend will participate in routing at the "Direct Gemini API" tier. Replicate already implements `ProviderBackend`; MCP is invoked via a different surface (Claude Code native MCP client, not a provider backend).

## Follow-up work (not in sub-project A)

- Refactor `generate.py` + `edit.py` into `scripts/backends/_gemini_direct.py` implementing `ProviderBackend`
- Add canonical Gemini task coverage to `_TASK_PARAM_MAPS` (`text-to-image`, `image-to-image`)
- Migrate MIME sniffing to `_canonical.normalize_image_to_data_uri()` instead of inline

Tracking: see Session 24 entry in `PROGRESS.md`.
