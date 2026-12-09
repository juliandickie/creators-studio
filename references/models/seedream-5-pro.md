# ByteDance Seedream 5.0 Pro (canonical model ID `seedream-5-pro`)

**Underlying model:** `bytedance/seedream-5-pro` on Replicate

**Hosting providers:**

- `replicate` - slug `bytedance/seedream-5-pro` (the only provider)

**Registry entry:** `scripts/registry/models.json` → `models.seedream-5-pro`. It is registered and selectable with `--model bytedance/seedream-5-pro` on `replicate_generate.py` and `replicate_edit.py`. It is not the default.

## Capabilities

- Text-to-image and image-to-image, up to 10 reference images
- Resolutions: standard mode supports `1K` (about 2 MP) and `2K` (about 4 MP). `1.5K` and `auto` are layer-decomposition sizes
- Ratios 1:1, 4:3, 3:4, 16:9, 9:16, 3:2, 2:3, 21:9, or `match_input_image` (the output then takes the first reference image's shape)
- Output `png` or `jpeg`, as a list of URLs

## Layer decomposition exists but is not wired

The model has a `layer_decomposition` input: one image in, a base image plus up to 16 element layers out, each with a stacking order, bounding box, name and description. On Replicate only the URLs come back. A test on 2026-12-09 returned four images in 77 s: the full background, then three layers cropped to their bounding boxes. The saucer was rebuilt in full, including the part hidden under the cup. Each layer's position, stacking order and name were lost, so the stack cannot be rebuilt. The plugin does not wire it. Use `split_layers` (Nano Banana 3), which returns full-canvas layers in order.

## Pricing (checked 2026-12-09)

$0.045 (1K) and $0.09 (2K) per image. Layer decomposition is $0.0225 or $0.045 per returned image.

## Measured behavior

- An identity edit (change the top) took 59 s at 1K. No refusal on people, unlike Seedance 2.0's E005 filter.
- Identity edits took 84 to 94 s in the blind test.

## When to choose it

Nano Banana 3 is first for identity edits. In the blind test on 2026-12-09 it won both studio headshots and the woman on stage against Seedream 5 Pro, which won one near-tie (the man's sweater change, "practically a tie"). Two comparisons tied. Nano Banana 3 was about 4 times faster (16 to 32 s against 84 to 94 s).

Use Seedream 5 Pro as the second opinion for an edit that must keep a person: when the user asks for it, wants a second take, or Nano Banana 3 refuses a brief or misses it twice.

## Authoritative source

- https://replicate.com/bytedance/seedream-5-pro (pinned as `dev-docs/bytedance-seedream-5-pro-llms.md`)
