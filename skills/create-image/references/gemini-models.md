# Gemini Image Generation Models

> Last updated: 2026-12-09 (v4.12.0, Nano Banana 3 became the default)
> Checked against Google's models page (https://ai.google.dev/gemini-api/docs/models)
> and deprecations page (https://ai.google.dev/gemini-api/docs/deprecations) on 2026-12-07,
> and against live API probes on 2026-12-09 (`docs/dev-notes/2026-12-09-nano-banana-3-and-seedream-5-findings.md`).

## Available Models

### gemini-nano-banana-3 - Nano Banana 3 (DEFAULT)
| Property | Value |
|----------|-------|
| **Model ID** | `gemini-nano-banana-3` |
| **Tier** | Nano Banana 3 (Flash) |
| **Status** | GA since 2026-12-08, no preview id, no shutdown date. **Default in every script and MCP tool.** Google lists it as the replacement for `gemini-3.1-flash-image`, not for 2.1 |
| **Aspect Ratios** | All 14 ratios, including 1:4, 4:1, 1:8, 8:1 |
| **Resolutions** | `1K`, `2K`, `4K`, `8K`, or an exact `WIDTHxHEIGHT` up to the 2K budget (see Exact sizes and 8K). **No `512`** (free HTTP 400) |
| **Reference Images** | Up to 14 (up to 4 characters, up to 10 objects) |
| **Thinking Levels** | `minimal`, `medium` (default), `high`. `low` is a free HTTP 400 |
| **New in 3** | Transparent backgrounds (`background`), PNG output (`responseFormat`), 8K and exact sizes, `upscale` task, layered SVG task, hard mask editing, prompt-driven cutouts and layer splits, depth, segmentation and surface-normal maps |
| **Also works** | Google Search grounding (`tools: [{googleSearch: {}}]`) |
| **Free Tier** | None. Paid tier only |
| **Cost** | $0.0336 (1K), $0.0504 (2K), $0.113 (4K), $0.3402 (8K) per image. Same as 2.1 up to 4K |
| **Best For** | Everything. Use 2.1 only when you want its exact earlier behavior |

Every feature in the table was verified live on 2026-12-09. Details and test results are in the dev note above.

### gemini-nano-banana-2.1 - Nano Banana 2.1 (former default, still selectable)
| Property | Value |
|----------|-------|
| **Model ID** | `gemini-nano-banana-2.1` |
| **Tier** | Nano Banana 2.1 (Flash) |
| **Status** | GA, released 2026-10-06, no shutdown date. Default from v4.11.0 to v4.11.x; since v4.12.0 an alternative at the same price |
| **Speed** | Fast |
| **Aspect Ratios** | All 14 ratios, including 1:4, 4:1, 1:8, 8:1 |
| **Resolutions** | `1K`, `2K`, `4K`. **No `512`** (the API returns HTTP 400 "Image size 512 is not supported for this model") |
| **Input Tokens** | 131,072 |
| **Reference Images** | Up to 14 (character resemblance for up to 4 characters, fidelity for up to 10 objects) |
| **Features** | Google Web and Image Search grounding, thinking levels `minimal`, `medium` (default), `high` |
| **Free Tier** | None. Paid tier only |
| **Cost** | $0.0336 (1K), $0.0504 (2K), $0.113 (4K) per image |
| **Best For** | Standard generation and editing when you do not need transparency, 8K, exact sizes or the image tasks. Rejects `background`, 8K, exact sizes, `task` and mask editing with a free HTTP 400 |

Verified live on 2026-12-07 through `generate.py` (2K, 4:3, returned 2400x1792 with correctly spelled product text).

### gemini-3.1-flash-image - Nano Banana 2
| Property | Value |
|----------|-------|
| **Model ID** | `gemini-3.1-flash-image` (the GA id of the old `-preview`) |
| **Status** | GA, no shutdown date. Google lists Nano Banana 3 as its replacement |
| **Resolutions** | `512`, `1K`, `2K`, `4K`. The only current model with `512` |
| **Thinking Levels** | `minimal` (default), `high` |
| **Free Tier** | None |
| **Cost** | $0.045 (512), $0.067 (1K), $0.101 (2K), $0.151 (4K) per image |
| **Best For** | Nothing by default. It costs about twice as much as Nano Banana 3, and even its 512 tier costs more than Nano Banana 3 at 1K |

### gemini-3.1-flash-lite-image - Nano Banana 2 Lite (budget and speed)
| Property | Value |
|----------|-------|
| **Model ID** | `gemini-3.1-flash-lite-image` |
| **Status** | GA, released 2026-06-30, no shutdown date. Google's replacement for `gemini-2.5-flash-image` |
| **Speed** | Fastest. Google targets under 2 seconds end to end |
| **Resolutions** | `1K` only. 2K and 4K are unsupported |
| **Input Tokens** | 65,536 |
| **Features** | Thinking levels `minimal` (default), `high`. **No search grounding** |
| **Limits** | Not tuned for multiple reference images or multi-turn sequential editing |
| **Cost** | $0.0336 per 1K image (same per-image price as Nano Banana 3 at 1K; cheaper input tokens) |
| **Best For** | High-volume 1K drafts where speed matters more than quality |

### gemini-2.5-flash-image - Nano Banana (original), RETIRING
Shuts down 2027-03-15. Google's replacement is `gemini-3.1-flash-lite-image`. Still callable until then, but no script pins it any more. 1K only, 10 aspect ratios (no 1:4, 4:1, 1:8, 8:1).

### gemini-3-pro-image - Nano Banana Pro
GA since 2026-05-28, no shutdown date. Not wired into this plugin and not tested here. Pass `--model gemini-3-pro-image` to try it; cost tracking falls back to Nano Banana 3 pricing for it.

## Shut Down - DO NOT USE

| Model | Shut down | Replacement |
|-------|-----------|-------------|
| `gemini-3.1-flash-image-preview` | 2026-06-25 | `gemini-nano-banana-2.1` |
| `gemini-3-pro-image-preview` | 2026-06-25 | `gemini-3-pro-image` |
| `gemini-2.5-flash-image-preview` | 2026-01-15 | `gemini-nano-banana-2.1` |
| `gemini-2.0-flash-preview-image-generation` | 2025-11-14 | `gemini-nano-banana-2.1` |

**Note:** A live call to `gemini-3.1-flash-image-preview` on 2026-12-07 still returned an image, so Google has not yet turned the endpoint off. It can stop at any time. An earlier version of this file said `gemini-3-pro-image-preview` shut down on 2026-03-09; that date belongs to the text model `gemini-3-pro-preview`.

**MCP server:** since v4.11.0 the plugin ships its own image server (`scripts/mcp_server.py`), which uses `gemini-nano-banana-3` by default (v4.12.0; it was `gemini-nano-banana-2.1` before) and accepts any model id. It replaced `@ycse/nanobanana-mcp` 1.1.1, which can only call the two shut-down preview ids. See `mcp-tools.md`.

## Domain-to-Model Routing

| Domain Mode | Recommended Model | Reason |
|---|---|---|
| Cinema, Landscape, Abstract | Nano Banana 3 | Thinking mode improves complex compositions |
| Product, Portrait | Nano Banana 3 | 2K/4K/8K resolution for fidelity; transparent product shots |
| UI, Infographic | Nano Banana 3 | Search grounding for factual diagrams, improved infographic layout |
| Logo | Nano Banana 3 | Text rendering; `svg` task for an editable vector |
| Editorial | Nano Banana 3 | Default |
| Transparent assets, cutouts, layers, masks, upscale | Nano Banana 3 only | The other Gemini models reject these requests |
| High-volume 1K drafts | Nano Banana 2 Lite | Fastest; same per-image price as Nano Banana 3 at 1K |

## Resolution Defaults by Domain

| Domain | Default `imageSize` | Rationale |
|--------|-------------------|-----------|
| Portrait, Product, Logo | `2K` | Fine detail and text fidelity |
| Cinema, Landscape | `2K` + widescreen ratio | Atmospheric depth at larger canvas |
| UI, Infographic | `1K` | Structured output doesn't benefit from 4K |
| Quick draft / preview | `1K` (`thinking: minimal`) | Cheapest tier ($0.0336). `512` is no longer worth it |
| Print / high fidelity | `4K` | High resolution for physical output |
| Large format | `8K` | About 10 times the 1K price ($0.3402), about 45 s, files near 40 MB |
| Fixed pixel deliverable | exact `WIDTHxHEIGHT` | Nano Banana 3 renders that size directly, so nothing is cropped |

## Aspect Ratios

All 14 ratios work on Nano Banana 3, 2.1, 2 and 2 Lite. `gemini-2.5-flash-image` supports only the first 10.

| Ratio | Orientation | Use Cases |
|-------|-------------|-----------|
| `1:1` | Square | Social posts, avatars, thumbnails |
| `16:9` | Landscape | Blog headers, YouTube thumbnails, presentations |
| `9:16` | Portrait | Stories, Reels, TikTok, mobile |
| `4:3` | Landscape | Product shots, classic display |
| `3:4` | Portrait | Book covers, portrait framing |
| `2:3` | Portrait | Pinterest pins, posters |
| `3:2` | Landscape | DSLR standard, photo prints |
| `4:5` | Portrait | Instagram portrait, social |
| `5:4` | Landscape | Large format photography |
| `21:9` | Ultra-wide | Cinematic, film-grade, ultra-wide monitors |
| `1:4` | Tall strip | Vertical banners, side panels |
| `4:1` | Wide strip | Website banners, headers |
| `1:8` | Extreme tall | Narrow vertical strips |
| `8:1` | Extreme wide | Ultra-wide banners |

Google's image-generation guide documents all four strip ratios for Nano Banana 2.1, and says 2.1 fixed the tiling artifacts on them at 2K and 4K.

## Resolution Tiers

Control output resolution with the `imageSize` parameter. Note the **UPPERCASE** requirement. Google rejects lowercase values such as `1k`.

| `imageSize` Value | Model Availability | Use Case |
|-------------------|-------------------|----------|
| `512` | Nano Banana 2 (`gemini-3.1-flash-image`) only | Rarely worth it; costs more than Nano Banana 3 at 1K |
| `1K` | All models | Standard web use, social media, drafts |
| `2K` | Nano Banana 3, 2.1, 2 | Quality assets, detailed work |
| `4K` | Nano Banana 3, 2.1, 2 | Print production, hero images, final assets |
| `8K` | Nano Banana 3 only | Large format. Others return a free HTTP 400 |
| `WIDTHxHEIGHT` | Nano Banana 3 only | Exact pixels, for example `1080x1350` |

**Notes:**
- Actual pixel dimensions depend on aspect ratio (for example, 4K at 16:9 = 5440x3060 on Nano Banana 3)
- **Never hard-code pixel sizes across hosts.** A 16:9 request at 8K returned 10880x6120 on Google's API (45 s, a 37.5 MB JPEG), while Replicate's card gives 8192x4608 for the same request
- Higher resolutions consume more tokens and cost more
- The API default is `1K` if `imageSize` is omitted. The plugin defaults to `2K`, so always pass `imageSize` explicitly

### Exact sizes and 8K

Nano Banana 3 takes `imageSize` as an exact `"<width>x<height>"` string. Verified 2026-12-09:

- `1080x1350` returned exactly 1080x1350 and was billed at the 2K tier (1,680 tokens).
- **An exact size is at most 4096 patches of 32x32 px, each side rounded up (the 2K tier), about 2048x2048 at 1:1.** `2048x2048`, `2560x1000` and `1448x1810` pass. `2047x2049`, `1831x2289`, `3547x1182` and `3840x2160` are a free HTTP 400 whose message wrongly blames the aspect ratio. For a larger deliverable, ask for `4K` or `8K` with an aspect ratio and downscale. `generate.py`, `edit.py` and the MCP server refuse a size Google would refuse before the call, and name the largest accepted size of that shape.
- Billing is by area: up to 1.1 MP bills as 1K, and any larger size Google accepts bills as 2K. `cost_tracker.py` also maps larger areas to 4K (up to 17 MP) and 8K, but no exact size Google accepts reaches them.
- A shape outside 1:8 to 8:1 is a free HTTP 400.
- `512` is a free HTTP 400 ("Image size 512 is not supported for this model").
- Nano Banana 2.1 rejects 8K and exact sizes.
- `social.py` sends an exact size with no aspect ratio, because the size carries its own shape. Placements over the budget (`yt-thumb`, `spotify-cover`) go out as `4K` with their ratio instead.
- With a reference image, a 2K request returns a full 2K-tier image (for example 1752x2336). The earlier note that reference-guided output comes back near 1K is false on Nano Banana 3.
- With no aspect ratio, the model keeps the input's shape for small edits but picks its own for scene changes (a stage scene came back 2720x1530 from a 2496x1664 source). Ask for the source's exact size when a result must line up with it.

### Resolution by Aspect Ratio (Pixel Dimensions)

Nano Banana 3 output dimensions, from Google's December 2026 image-generation guide. Six live measurements on 2026-12-09 matched it exactly (4:3 and 4:5 at 1K, 3:4, 3:2 and 16:9 at 2K, 16:9 at 8K):

| Ratio | 1K | 2K | 4K | 8K |
|-------|----|----|----|----|
| 1:1 | 1024x1024 | 2048x2048 | 4096x4096 | 8192x8192 |
| 1:4 | 512x2048 | 1024x4096 | 2048x8192 | 4096x16384 |
| 1:8 | 352x2816 | 704x5632 | 1408x11264 | 2816x22528 |
| 2:3 | 832x1248 | 1664x2496 | 3328x4992 | 6656x9984 |
| 3:2 | 1248x832 | 2496x1664 | 4992x3328 | 9984x6656 |
| 3:4 | 864x1152 | 1752x2336 | 3504x4672 | 7008x9344 |
| 4:1 | 2048x512 | 4096x1024 | 8192x2048 | 16384x4096 |
| 4:3 | 1152x864 | 2336x1752 | 4672x3504 | 9344x7008 |
| 4:5 | 895x1120 | 1817x2272 | 3634x4544 | 7268x9088 |
| 5:4 | 1120x895 | 2272x1817 | 4544x3634 | 9088x7268 |
| 8:1 | 2816x352 | 5632x704 | 11264x1408 | 22528x2816 |
| 9:16 | 756x1344 | 1530x2720 | 3060x5440 | 6120x10880 |
| 16:9 | 1344x756 | 2720x1530 | 5440x3060 | 10880x6120 |
| 21:9 | 1493x640 | 3061x1312 | 6122x2624 | 12244x5248 |

Nano Banana 2.1 and 2 return slightly different sizes, from Google's guide (checked 2026-12-07):

| Ratio | 1K | 2K | 4K |
|-------|----|----|----|
| 1:1 | 1024x1024 | 2048x2048 | 4096x4096 |
| 1:4 | 512x2048 | 1024x4096 | 2048x8192 |
| 1:8 | 384x3072 | 768x6144 | 1536x12288 |
| 2:3 | 848x1264 | 1696x2528 | 3392x5056 |
| 3:2 | 1264x848 | 2528x1696 | 5056x3392 |
| 3:4 | 896x1200 | 1792x2400 | 3584x4800 |
| 4:1 | 2048x512 | 4096x1024 | 8192x2048 |
| 4:3 | 1200x896 | 2400x1792 | 4800x3584 |
| 4:5 | 928x1152 | 1856x2304 | 3712x4608 |
| 5:4 | 1152x928 | 2304x1856 | 4608x3712 |
| 8:1 | 3072x384 | 6144x768 | 12288x1536 |
| 9:16 | 768x1376 | 1536x2752 | 3072x5504 |
| 16:9 | 1376x768 | 2752x1536 | 5504x3072 |
| 21:9 | 1584x672 | 3168x1344 | 6336x2688 |

## Input Limits

| Limit | Value | Notes |
|-------|-------|-------|
| Max images per prompt | 14 | 10 object refs + 4 character refs (Nano Banana 3, 2.1, 2). Upscale takes 1 to 14 images and no text |
| Max image size (inline) | 7 MB | Direct upload / console |
| Max image size (GCS) | 30 MB | Via Google Cloud Storage URI |
| Total request size | 500 MB | All inputs combined |
| Supported image formats | JPEG, PNG, WebP, HEIC, HEIF | |
| Max people (high-fidelity) | 5 | For reliable character consistency |
| Max objects (high-fidelity) | 6 | For reliable object preservation |
| Recommended prompt length | 100-300 words | Diminishing returns past ~300 words |
| Max input tokens | 131,072 | Full context window |
| Mask (hard mask editing) | PNG, same pixel size as the base image | White pixels (above 127) change, black stay; at least one white pixel; base image from 512x512 up to the 2K size, at most 8:1. Cover the whole object and its shadow |
| Video input | Documented by Google | Not tested here |

## API Configuration

### Endpoint
```
https://generativelanguage.googleapis.com/v1beta/models/{model-id}:generateContent
```

### Required Parameters
```json
{
  "contents": [{"parts": [{"text": "your prompt here"}]}],
  "generationConfig": {
    "responseModalities": ["TEXT", "IMAGE"],
    "imageConfig": {
      "aspectRatio": "16:9",
      "imageSize": "2K"
    }
  }
}
```

### Image-Only Output Mode
Force the model to return only an image (no text response):
```json
{
  "generationConfig": {
    "responseModalities": ["IMAGE"]
  }
}
```

### Background, PNG output and tasks (Nano Banana 3)
```json
{
  "generationConfig": {
    "imageConfig": {"background": "TRANSPARENT", "task": "UPSCALE"},
    "responseFormat": {"image": {"mimeType": "IMAGE_PNG"}}
  }
}
```
- `imageConfig.background`: `AUTO`, `TRANSPARENT` or `OPAQUE`. `TRANSPARENT` returned a 1024x1024 RGBA PNG (78.3% fully transparent, 16.0% opaque, 5.7% partial for soft mist). On 2.1 it is a free 400.
- `responseFormat.image.mimeType`: `IMAGE_PNG` returned an opaque RGB PNG. The default stays JPEG. This is not a field inside `imageConfig` (the 2026-12-07 note said it was impossible; it was wrong). `delivery: URI` is accepted but ignored.
- `imageConfig.task`: `UPSCALE` (images only; a text part is a free 400; 8K needs a 2K-tier input; with no size the default is 2K) or `SVG_LAYERING` (the reply holds a `MEDIA_PROCESSING` tool call, an `image/svg+xml` part, then a PNG preview).
- `parts[].imageMetadata.referenceType`: `BASE_IMAGE` and `MASK`, for hard mask editing.
- `candidateCount: 2` is a free 400. One call can still return several images when the prompt asks for them (cutouts, layers, matching sets), and each returned image is billed.

### Thinking Level
Control how much the model "thinks" before generating. Higher levels improve complex compositions but increase latency:
```json
{
  "generationConfig": {
    "thinkingConfig": {
      "thinkingLevel": "medium"
    }
  }
}
```
Levels: Nano Banana 3 and 2.1 accept `minimal`, `medium` (default), `high` (`low` is a free 400 on Nano Banana 3). Nano Banana 2 and 2 Lite accept `minimal` (default), `high`. On Replicate, Nano Banana 3 exposes only `minimal` and `high`. Use `high` for dense layouts and layer splits, `minimal` for fast drafts. Upscale ignores thinking.

### Thinking Visibility

Enable thought visibility to see the model's reasoning process:
```json
{
  "generationConfig": {
    "thinkingConfig": {
      "includeThoughts": true
    }
  }
}
```

When enabled, the response includes interim "thought" parts:
- **Thought text** -- the model's reasoning about composition, style, and approach
- **Thought images** -- interim draft images the model generates while refining (not charged)
- Only the final image is the deliverable; thought images show the refinement process

**When thinking helps most:**
- Complex multi-element compositions (5+ elements to arrange)
- Mathematical or scientific visualizations
- Architectural/spatial problems
- Any prompt requiring logical reasoning about layout

### Google Search Grounding
Ground generation in real-world visual references. Supports web and image search on Nano Banana 3 (verified 2026-12-09), 2.1 and 2 (not on 2 Lite):
```json
{
  "tools": [{"googleSearch": {}}]
}
```
**Prompt pattern:** `[Search/source request] + [Analytical task] + [Visual translation]`

Example: "Search for the latest SpaceX Starship design, analyze its proportions and markings, then generate a photorealistic image of it at sunset on the launch pad."

### Perception maps

Nano Banana 3 can return pixel-aligned maps from one input image, steered by plain words. No request field is needed; ask through `edit_image` (or `edit.py --prompt`) with `output_format: "png"` and `thinking: "high"` for crowded scenes. Google documents three kinds:

- **Depth.** Verified 2026-12-09: "a monocular depth map of this image as a grayscale image, near is white" returned a correct map. Google's guide also gives a metric depth prompt that uses a rainbow scale, and a variant for glass (ignore the glass to read the scene behind it, or treat it as opaque to measure its surface).
- **Segmentation.** Flat solid colors per instance on black, including hundreds of repeating objects in one call.
- **Surface normals.** Camera-space normals encoded in RGB.

Only the depth prompt was tested here. For segmentation and normals use Google's prompt templates in the pinned guide, `dev-docs/nano-banana-3-image-generation-guide.md` in the workspace. Always save these as PNG: JPEG compression changes the encoded values.

### Multi-Image Input
Up to 14 reference images can be provided:
- **10 object references** -- for style, composition, or visual matching
- **4 character references** -- assign distinct names to preserve features across generations

Useful for character consistency, style transfer, and brand-aligned generation.

### Interactions API

Google's image guide now teaches only `POST /v1beta/interactions`. Every Nano Banana 3 feature in this file also works on `generateContent`, so the plugin stays on `generateContent`. Watch Google's changelog for features that ship on Interactions only.

### Timeouts

Google asks for a client timeout of 300 s or more for layer splits and for 4K or 8K at high thinking. The plugin's client timeout is 600 s (`generate.post_gemini`).

## Rate Limits by Tier

| Tier | RPM | RPD | Notes |
|------|-----|-----|-------|
| Free | - | - | Not available for Nano Banana 3, 2.1, 2 or 2 Lite (checked 2026-12-09) |
| Tier 1 (billing enabled) | 150-300 | 1,500-10,000 | Production workloads |
| Tier 2 ($250+ spend) | 1,000+ | Unlimited | High-volume |
| Enterprise | Custom | Custom | Contact Google |

## Pricing

Per-image prices from Google's model pages and Replicate's model pages, checked 2026-12-07 (Nano Banana 3 on 2026-12-09).

| Model | Resolution | Cost per Image | Notes |
|-------|-----------|---------------|-------|
| Nano Banana 3 | 1K | $0.0336 | Default model |
| Nano Banana 3 | 2K | $0.0504 | Default resolution |
| Nano Banana 3 | 4K | $0.113 | |
| Nano Banana 3 | 8K | $0.3402 | About 45 s |
| Nano Banana 2.1 | 1K / 2K / 4K | $0.0336 / $0.0504 / $0.113 | Same prices as Nano Banana 3 |
| Nano Banana 2 (`gemini-3.1-flash-image`) | 512 / 1K / 2K / 4K | $0.045 / $0.067 / $0.101 / $0.151 | About twice the 2.1 price |
| Nano Banana 2 Lite | 1K | $0.0336 | 1K only |
| Batch API | Any | 50% discount | Asynchronous, higher latency |
| Replicate (`google/nano-banana-3`) | 1K / 2K / 4K / 8K | $0.0336 / $0.0504 / $0.1134 / $0.3402 | Fallback backend, simpler auth |
| Replicate (`google/nano-banana-2.1`) | 1K / 2K / 4K | $0.0336 / $0.0504 / $0.1134 | Alternative |

None of the current image models has a free tier on the Gemini API. Every returned image is billed, so a layer split with 3 layers bills 3 images, and an exact size is billed by area (see Exact sizes and 8K).

## Image Output Specs

| Property | Value |
|----------|-------|
| **Format** | JPEG by default. PNG with `responseFormat` (`output_format: "png"`), always PNG (RGBA) when the background is transparent. SVG plus a PNG preview for the svg task. The scripts name each file by its real format |
| **Max Resolution** | 8K tier on Nano Banana 3 (10880x6120 at 16:9 measured on 2026-12-09); 4K tier (4096x4096 at 1:1, 5504x3072 at 16:9) on 2.1 and 2 |
| **Color Space** | sRGB |
| **Text Rendering** | Supported -- excellent under 25 characters |
| **Style Control** | Via prompt engineering |

## Safety Filters

Gemini uses a two-layer safety architecture:

1. **Input filters** -- block prompts containing prohibited content before generation
2. **Output filters** -- analyze generated images and block unsafe results

| `finishReason` | Meaning | Retryable? |
|----------------|---------|:----------:|
| `STOP` | Successful generation | N/A |
| `IMAGE_SAFETY` | Output blocked by safety filter | Rephrase prompt |
| `PROHIBITED_CONTENT` | Content policy violation | No -- topic is blocked |
| `SAFETY` | General safety block | Rephrase prompt |
| `RECITATION` | Detected copyrighted content | Rephrase prompt |

**Known issue:** Filters are known to be overly cautious -- benign prompts may be blocked. Iterate with rephrased wording if this happens.

## Content Credentials

- **SynthID watermarks** are always embedded in generated images (invisible, machine-readable)
- **C2PA metadata** is included on paid outputs (verifiable provenance chain)

## Watermark Behavior by Tier

| Tier | SynthID (invisible) | Visible Watermark | C2PA Metadata |
|------|:-------------------:|:-----------------:|:-------------:|
| Free | ✅ | ✅ Gemini sparkle | ❌ |
| Google AI Pro ($20/mo) | ✅ | ✅ Gemini sparkle | ❌ |
| Google AI Ultra | ✅ | ❌ None | ✅ |
| AI Studio (API) | ✅ | ❌ None | ✅ |
| Vertex AI | ✅ | ❌ None | ✅ |

**SynthID** is always embedded -- invisible, machine-readable watermark for AI content detection.
**C2PA** provides verifiable provenance chain for paid/enterprise outputs.

## Key Limitations
- No video generation (image only)
- Transparent backgrounds, cutouts, layers, masks, upscale and SVG need Nano Banana 3. Other models cannot do them, and the green screen workaround is only a fallback for those models (see `post-processing.md`)
- SVG layering redraws the scene, so use it for flat artwork, not photos
- Text rendering quality varies -- keep text under 25 characters for best results
- Safety filters may block some prompts (violence, NSFW, public figures) -- known to be overly cautious
- Session context resets between Claude Code conversations
- `imageSize` values MUST be uppercase -- lowercase fails silently
- No batch parameter: `candidateCount: 2` is a free 400. One call can still return several images when the prompt asks for them (matching sets, cutouts, layers); each is billed
- No negative prompt parameter -- use semantic reframing instead
