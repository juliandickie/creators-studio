# Nano Banana 3 and Seedream 5 findings, 2026-12-09

Live probes against the Gemini API (`generativelanguage.googleapis.com/v1beta`, `generateContent`) and Replicate while moving the plugin to Nano Banana 3 (v4.12.0). Each finding says how it was tested. A 400 for a bad value costs nothing. An accepted image request costs one image per returned image. Spend for all probes on 2026-12-09: about $1.20 on Google and $0.31 on Replicate, plus about $1.90 for the blind split tests.

This note corrects one claim in [2026-12-07-gemini-image-api-findings.md](2026-12-07-gemini-image-api-findings.md): PNG output is possible. The field is `generationConfig.responseFormat.image.mimeType`, not a field inside `imageConfig`.

## Models

**gemini-nano-banana-3:** GA since 2026-12-08, no preview id, no free tier. Google lists it as the replacement for `gemini-3.1-flash-image`, not for `gemini-nano-banana-2.1`, which stays available. Found with `GET /v1beta/models` (free). Same price as 2.1 up to 4K.

**Replicate google/nano-banana-3:** published 2026-12-08. Its schema exposes only `prompt`, `image_input`, `aspect_ratio` (10 ratios plus `match_input_image`, no 1:4, 4:1, 1:8 or 8:1), `resolution` (1K, 2K, 4K, 8K), `transparent_background`, `thinking_level` (high or minimal) and `output_format` (jpg or png). No layers, SVG, masks, upscale, exact sizes or search grounding. Output is a single URL string.

**bytedance/seedream-5-lite (Replicate):** inputs `size` 2K or 3K, `aspect_ratio` (1:1, 4:3, 3:4, 16:9, 9:16, 3:2, 2:3, 21:9 or `match_input_image`), up to 14 `image_input`, `sequential_image_generation` (disabled or auto), `max_images` 1 to 15, `output_format` png or jpeg. Output is a list of URLs.

**bytedance/seedream-5-pro (Replicate):** inputs `size` 1K, 1.5K, 2K or auto, the same ratios, up to 10 `image_input`, `layer_decomposition`, `output_format` png or jpeg. Output is a list of URLs.

## New Gemini request fields (all verified live)

Field names come from the API discovery document (`$discovery/rest?version=v1beta`, revision 20261208, free).

**`generationConfig.imageConfig.background`:** `AUTO`, `TRANSPARENT` or `OPAQUE`. TRANSPARENT returned a 1024x1024 RGBA PNG: 78.3% fully transparent, 16.0% opaque and 5.7% partial (soft mist). On Nano Banana 2.1 it is a free 400, "Transparent image generation is not supported by this model".

**`generationConfig.responseFormat.image.mimeType`:** `IMAGE_PNG` returned an opaque RGB PNG. Default output stays JPEG.

**`generationConfig.responseFormat.image.delivery: URI`:** accepted but ignored on this API; the image still came back inline.

**`generationConfig.imageConfig.imageSize`:** 1K, 2K, 4K, 8K, or an exact `"<width>x<height>"`. `1080x1350` returned exactly 1080x1350 and was billed at the 2K tier (1,680 tokens). Shapes outside 1:8 to 8:1 are a free 400. **Added later on 2026-12-09:** an exact size is at most 4096 patches of 32x32 px, each side rounded up (the 2K tier). `2048x2048`, `2560x1000`, `1448x1810` and `1080x1350` pass; `2047x2049`, `1600x2624`, `1831x2289`, `1832x2288`, `3547x1182` and `3840x2160` are a free 400 whose message wrongly says the aspect ratio must be between 1:8 and 8:1. `512` is a free 400 ("Image size 512 is not supported for this model"). Nano Banana 2.1 rejects 8K and exact sizes.

**8K:** 16:9 at 8K returned 10880x6120 in 45 s, a 37.5 MB JPEG, 11,340 tokens ($0.34). Replicate's card says 8192x4608 for the same request, so never hard-code pixel sizes across hosts.

**`generationConfig.imageConfig.task: UPSCALE`:** images only. A text part is a free 400. A 1152x864 input at `4K` returned 4608x3456 in 22 s, billed at the 4K tier. Google's rules: 8K needs a 2K-tier input; with no size the default is 2K.

**`generationConfig.imageConfig.task: SVG_LAYERING`:** the reply holds a `toolCall` and `toolResponse` of type `MEDIA_PROCESSING`, then an `image/svg+xml` part, then a PNG preview. A logo prompt returned 957 bytes of clean SVG with named groups (`rising-sun`, `mountain-peak`), about $0.014. On a photo it returned a 2.8 MB SVG of named groups holding embedded rasters, but the scene was recomposed (the cup came back about twice as large). Use it for flat artwork, not photos. ImageMagick renders its SVG wrongly; Chrome renders it correctly.

**`parts[].imageMetadata.referenceType`:** `BASE_IMAGE` and `MASK`. A binary PNG mask over the cup replaced it with a glass of orange juice and kept the rest. Where the mask did not cover the saucer, a ghost of the saucer stayed: masks must cover the whole object and its shadow.

**`thinkingConfig.thinkingLevel`:** `MINIMAL`, `MEDIUM` (the default) and `HIGH` work on Nano Banana 3. `LOW` is a free 400. Replicate exposes only high and minimal.

**`candidateCount: 2`:** free 400, "Multiple candidates is not enabled for this model". One call can still return several images when the prompt asks for them.

**Google Search grounding:** works on Nano Banana 3 (`tools: [{googleSearch: {}}]`).

**Video input:** documented by Google, not tested.

## Prompt-driven features (no request field)

**Cutout, one object:** an input photo, `background: TRANSPARENT` and "Cut out only the espresso cup, its saucer, the spoon and the rising steam" returned a clean 1152x864 RGBA PNG at the object's original position.

**Cutout, several objects:** "Extract the notebook, the pen and the coffee cup ... as three separate images" returned three RGBA PNGs in one reply, each object centred and enlarged (not at its original position). Each returned image is billed.

**Layer decomposition:** Google's wording ("Decompose this image into N separate full-canvas registered layers, keeping every element at its EXACT original pixel coordinates ...") with PNG output and no background setting returned layer 0 as an opaque, cleanly inpainted background, then one full-canvas RGBA layer per named element at its original position. Recombined, the stack matched the original to a mean absolute difference of 7.7 of 255. Took 20 s at 1K, billed as 3 images. Cast shadows are not separated.

**Depth map:** "a monocular depth map of this image as a grayscale image, near is white" returned a correct depth map.

**Edit an existing transparent PNG:** with `background: TRANSPARENT` the alpha channel was kept.

**Matching sets:** asked for "4 separate images, one per scene", Nano Banana 3 returned all four in one call (6,720 tokens at 2K, 50 to 69 s), in each of four briefs.

## Reference images and shape

**Resolution:** a 2K request with a reference image returned a full 2K-tier image (for example 1752x2336). The old note that reference-guided output comes back near 1K is false on Nano Banana 3 and was removed from `generate.py`.

**Shape:** with no aspect ratio, the model keeps the input's shape for small edits but picks its own for scene changes (a stage scene came back 2720x1530 from a 2496x1664 source). Layers therefore ask for the source's exact size, capped at the 2K tier.

## Replicate behaviour

**Nano Banana 3:** transparent 1K in 11 s, RGBA PNG.

**Seedream 5 Lite:** a person in a home office rendered at 2496x1664 in 36 s. A 3-image fox mascot set in 115 s, character consistent across all three.

**Seedream 5 Pro:** an identity edit (change the top) in 59 s at 1K. No refusal on people, unlike Seedance 2.0's E005 filter.

**Seedream 5 Pro layer decomposition:** 77 s, four images: the full background, then three layers cropped to their bounding boxes (872x491 and similar). The saucer was rebuilt in full, including the part hidden under the cup. Replicate returns only the URLs, so each layer's position, stacking order and name are lost and the stack cannot be rebuilt. Not wired into the plugin.

**Timing in the blind tests:** Seedream 5 Pro identity edits took 84 to 94 s against 16 to 32 s for Nano Banana 3. Seedream 5 Lite sets took 85 to 159 s against 50 to 69 s.

## Blind split test, Nano Banana 3 against Seedream 5

**Setup:** 10 comparisons judged blind by Julian on 2026-12-09 on a private artifact page. Six identity edits (two source portraits, one from each model family, each with a studio headshot, a conference-stage scene and "change only the top"), Nano Banana 3 against Seedream 5 Pro at 2K. Four matching sets of four images (tooth mascot, dentist storyboard, scanner product set, brand carousel), Nano Banana 3 against Seedream 5 Lite at 2K. Every image re-encoded to the same size and format with metadata stripped; A and B assigned at random per test.

**Result:** Nano Banana 3 7, Seedream 1, ties 2.

**Identity edits:** Nano Banana 3 won both headshots and the woman on stage. Seedream 5 Pro won the man's sweater change, which the judge called "practically a tie". The man on stage and the woman's sweater change were ties.

**Matching sets:** Nano Banana 3 won all four. The judge's notes: the carousel was "no contest"; the scanner set was "way better" (some scan windows still faced the wrong way, a prompt fix); in the storyboard Seedream drew a patient who looked like the dentist and repeated the walking shot, while Nano Banana 3 told the morning-to-evening story; Seedream tucked the mascot's feet under the covers where Nano Banana 3 left them out.

**Prompt lessons:** with no aspect ratio, Nano Banana 3 turned the stage scene landscape while Seedream kept the source shape. The judge preferred results that dressed the person for the setting over results that kept the source clothes, so a scene change should name the outfit rather than say "keep them exactly as they are".

**Decision:** Nano Banana 3 stays first for identity edits and matching sets. Seedream stays registered as a second opinion and a fallback when Nano Banana 3 refuses or misses a brief twice.

**Limits:** one judge, one sample per model per prompt, 10 comparisons. It settles the default, not every edge case. Example-based editing (Seedream 5 Lite) and Seedream 5 Pro layer decomposition were not compared.

## Prices (checked on Google's and Replicate's pages, 2026-12-09)

**Nano Banana 3 on Google:** $0.0336 (1K), $0.0504 (2K), $0.113 (4K), $0.3402 (8K) per image; batch is half. Input $1.50 per million tokens; text and thinking output $7.50 per million.

**Nano Banana 3 on Replicate:** $0.0336, $0.0504, $0.1134, $0.3402.

**Seedream 5 Lite:** $0.035 per output image.

**Seedream 5 Pro:** $0.045 (1K) and $0.09 (2K) per image; layer decomposition $0.0225 or $0.045 per returned image.

**Exact sizes:** billed by area. The plugin maps them to tiers by these limits, read off Google's size table: up to 1.1 MP is 1K, up to 4.4 MP is 2K, up to 17 MP is 4K, above that 8K. **Corrected later on 2026-12-09:** Google rejects an exact size over the 2K budget (see `imageSize` above), so an exact size only ever bills as 1K or 2K.

## Things Google documents that change how the plugin talks to the API

**Interactions API:** Google's image guide now teaches only `POST /v1beta/interactions`. Every feature above also works on `generateContent`, so the plugin stays on it. Watch for features that ship on Interactions only.

**Timeouts:** Google asks for 300 s or more for layer splits and 4K or 8K at high thinking. The plugin's client timeout is now 600 s.
