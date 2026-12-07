# Gemini Image Generation Models

> Last updated: 2026-12-07
> Checked against Google's models page (https://ai.google.dev/gemini-api/docs/models)
> and deprecations page (https://ai.google.dev/gemini-api/docs/deprecations) on 2026-12-07.

## Available Models

### gemini-nano-banana-2.1 - Nano Banana 2.1 (DEFAULT)
| Property | Value |
|----------|-------|
| **Model ID** | `gemini-nano-banana-2.1` |
| **Tier** | Nano Banana 2.1 (Flash) |
| **Status** | GA, released 2026-10-06, no shutdown date. **Default in every script.** |
| **Speed** | Fast |
| **Aspect Ratios** | All 14 ratios, including 1:4, 4:1, 1:8, 8:1 |
| **Resolutions** | `1K`, `2K`, `4K`. **No `512`** (the API returns HTTP 400 "Image size 512 is not supported for this model") |
| **Input Tokens** | 131,072 |
| **Reference Images** | Up to 14 (character resemblance for up to 4 characters, fidelity for up to 10 objects) |
| **Features** | Google Web and Image Search grounding, thinking levels `minimal`, `medium` (default), `high` |
| **Free Tier** | None. Paid tier only |
| **Cost** | $0.0336 (1K), $0.0504 (2K), $0.113 (4K) per image |
| **Best For** | All standard generation and editing |

Verified live on 2026-12-07 through `generate.py` (2K, 4:3, returned 2400x1792 with correctly spelled product text).

### gemini-3.1-flash-image - Nano Banana 2
| Property | Value |
|----------|-------|
| **Model ID** | `gemini-3.1-flash-image` (the GA id of the old `-preview`) |
| **Status** | GA, no shutdown date. Google recommends 2.1 for new work |
| **Resolutions** | `512`, `1K`, `2K`, `4K`. The only current model with `512` |
| **Thinking Levels** | `minimal` (default), `high` |
| **Free Tier** | None |
| **Cost** | $0.045 (512), $0.067 (1K), $0.101 (2K), $0.151 (4K) per image |
| **Best For** | Nothing by default. It costs about twice as much as 2.1, and even its 512 tier costs more than 2.1 at 1K |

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
| **Cost** | $0.0336 per 1K image (same per-image price as 2.1 at 1K; cheaper input tokens) |
| **Best For** | High-volume 1K drafts where speed matters more than quality |

### gemini-2.5-flash-image - Nano Banana (original), RETIRING
Shuts down 2027-03-15. Google's replacement is `gemini-3.1-flash-lite-image`. Still callable until then, but no script pins it any more. 1K only, 10 aspect ratios (no 1:4, 4:1, 1:8, 8:1).

### gemini-3-pro-image - Nano Banana Pro
GA since 2026-05-28, no shutdown date. Not wired into this plugin and not tested here. Pass `--model gemini-3-pro-image` to try it; cost tracking falls back to Nano Banana 2.1 pricing for it.

## Shut Down - DO NOT USE

| Model | Shut down | Replacement |
|-------|-----------|-------------|
| `gemini-3.1-flash-image-preview` | 2026-06-25 | `gemini-nano-banana-2.1` |
| `gemini-3-pro-image-preview` | 2026-06-25 | `gemini-3-pro-image` |
| `gemini-2.5-flash-image-preview` | 2026-01-15 | `gemini-nano-banana-2.1` |
| `gemini-2.0-flash-preview-image-generation` | 2025-11-14 | `gemini-nano-banana-2.1` |

**Note:** A live call to `gemini-3.1-flash-image-preview` on 2026-12-07 still returned an image, so Google has not yet turned the endpoint off. It can stop at any time. An earlier version of this file said `gemini-3-pro-image-preview` shut down on 2026-03-09; that date belongs to the text model `gemini-3-pro-preview`.

**MCP server:** since v4.11.0 the plugin ships its own image server (`scripts/mcp_server.py`), which uses `gemini-nano-banana-2.1` by default and accepts any model id. It replaced `@ycse/nanobanana-mcp` 1.1.1, which can only call the two shut-down preview ids. See `mcp-tools.md`.

## Domain-to-Model Routing

| Domain Mode | Recommended Model | Reason |
|---|---|---|
| Cinema, Landscape, Abstract | Nano Banana 2.1 | Thinking mode improves complex compositions |
| Product, Portrait | Nano Banana 2.1 | 2K/4K resolution for fidelity |
| UI, Infographic | Nano Banana 2.1 | Search grounding for factual diagrams, improved infographic layout |
| Logo | Nano Banana 2.1 | Improved text rendering |
| Editorial | Nano Banana 2.1 | Default |
| High-volume 1K drafts | Nano Banana 2 Lite | Fastest; same per-image price as 2.1 at 1K |

## Resolution Defaults by Domain

| Domain | Default `imageSize` | Rationale |
|--------|-------------------|-----------|
| Portrait, Product, Logo | `2K` | Fine detail and text fidelity |
| Cinema, Landscape | `2K` + widescreen ratio | Atmospheric depth at larger canvas |
| UI, Infographic | `1K` | Structured output doesn't benefit from 4K |
| Quick draft / preview | `1K` | Cheapest tier on 2.1 ($0.0336). `512` is no longer worth it |
| Print / high fidelity | `4K` | Maximum resolution for physical output |

## Aspect Ratios

All 14 ratios work on Nano Banana 2.1, Nano Banana 2 and Nano Banana 2 Lite. `gemini-2.5-flash-image` supports only the first 10.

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
| `512` | Nano Banana 2 (`gemini-3.1-flash-image`) only | Rarely worth it; costs more than 2.1 at 1K |
| `1K` | All models | Standard web use, social media, drafts |
| `2K` | Nano Banana 2.1, Nano Banana 2 | Quality assets, detailed work |
| `4K` | Nano Banana 2.1, Nano Banana 2 | Print production, hero images, final assets |

**Notes:**
- Actual pixel dimensions depend on aspect ratio (for example, 4K at 16:9 = 5504x3072)
- Higher resolutions consume more tokens and cost more
- The API default is `1K` if `imageSize` is omitted. The plugin defaults to `2K`, so always pass `imageSize` explicitly

### Resolution by Aspect Ratio (Pixel Dimensions)

Nano Banana 2.1 output dimensions, from Google's image-generation guide (checked 2026-12-07):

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
| Max images per prompt | 14 | 10 object refs + 4 character refs |
| Max image size (inline) | 7 MB | Direct upload / console |
| Max image size (GCS) | 30 MB | Via Google Cloud Storage URI |
| Total request size | 500 MB | All inputs combined |
| Supported image formats | JPEG, PNG, WebP, HEIC, HEIF | |
| Max people (high-fidelity) | 5 | For reliable character consistency |
| Max objects (high-fidelity) | 6 | For reliable object preservation |
| Recommended prompt length | 100-300 words | Diminishing returns past ~300 words |
| Max input tokens | 131,072 | Full context window |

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
Levels: Nano Banana 2.1 accepts `minimal`, `medium` (default), `high`. Nano Banana 2 and 2 Lite accept `minimal` (default), `high`.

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
Ground generation in real-world visual references. Supports web and image search on Nano Banana 2.1 and 2 (not on 2 Lite):
```json
{
  "tools": [{"googleSearch": {}}]
}
```
**Prompt pattern:** `[Search/source request] + [Analytical task] + [Visual translation]`

Example: "Search for the latest SpaceX Starship design, analyze its proportions and markings, then generate a photorealistic image of it at sunset on the launch pad."

### Multi-Image Input
Up to 14 reference images can be provided:
- **10 object references** -- for style, composition, or visual matching
- **4 character references** -- assign distinct names to preserve features across generations

Useful for character consistency, style transfer, and brand-aligned generation.

## Rate Limits by Tier

| Tier | RPM | RPD | Notes |
|------|-----|-----|-------|
| Free | - | - | Not available for Nano Banana 2.1, 2 or 2 Lite (checked 2026-12-07) |
| Tier 1 (billing enabled) | 150-300 | 1,500-10,000 | Production workloads |
| Tier 2 ($250+ spend) | 1,000+ | Unlimited | High-volume |
| Enterprise | Custom | Custom | Contact Google |

## Pricing

Per-image prices from Google's model pages and Replicate's model pages, checked 2026-12-07.

| Model | Resolution | Cost per Image | Notes |
|-------|-----------|---------------|-------|
| Nano Banana 2.1 | 1K | $0.0336 | Default model |
| Nano Banana 2.1 | 2K | $0.0504 | Default resolution |
| Nano Banana 2.1 | 4K | $0.113 | |
| Nano Banana 2 (`gemini-3.1-flash-image`) | 512 / 1K / 2K / 4K | $0.045 / $0.067 / $0.101 / $0.151 | About twice the 2.1 price |
| Nano Banana 2 Lite | 1K | $0.0336 | 1K only |
| Batch API | Any | 50% discount | Asynchronous, higher latency |
| Replicate (`google/nano-banana-2.1`) | 1K / 2K / 4K | $0.0336 / $0.0504 / $0.1134 | Fallback backend, simpler auth |

None of the current image models has a free tier on the Gemini API.

## Image Output Specs

| Property | Value |
|----------|-------|
| **Format** | JPEG bytes as returned on 2026-12-07 (`generate.py` still saves them with a `.png` name) |
| **Max Resolution** | 4K tier (4096x4096 at 1:1, 5504x3072 at 16:9) on Nano Banana 2.1 and 2 |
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
- No transparent backgrounds (PNG but always with background -- use green screen workaround)
- Text rendering quality varies -- keep text under 25 characters for best results
- Safety filters may block some prompts (violence, NSFW, public figures) -- known to be overly cautious
- Session context resets between Claude Code conversations
- `imageSize` values MUST be uppercase -- lowercase fails silently
- Gemini generates ONE image per API call -- no batch parameter exists
- No negative prompt parameter -- use semantic reframing instead
