# ByteDance Seedream 5.0 Lite (canonical model ID `seedream-5-lite`)

**Underlying model:** `bytedance/seedream-5-lite` on Replicate

**Hosting providers:**

- `replicate` - slug `bytedance/seedream-5-lite` (the only provider)

**Registry entry:** `scripts/registry/models.json` → `models.seedream-5-lite`. It is registered and selectable with `--model bytedance/seedream-5-lite` on `replicate_generate.py` and `replicate_edit.py`. It is not the default.

## Capabilities

- Text-to-image and image-to-image, 1 to 14 images in `image_input`
- Sequential sets: `sequential_image_generation` `auto` with `max_images` 1 to 15 (input plus output cannot exceed 15). The plugin flag is `--max-images`
- Example-based editing: give a before and after pair, then a new image. Not compared in the blind test
- Resolutions `2K` (2048 px) and `3K` (3072 px)
- Ratios 1:1, 4:3, 3:4, 16:9, 9:16, 3:2, 2:3, 21:9, or `match_input_image`
- Output `png` or `jpeg`, as a list of URLs
- Prompt up to 4000 characters; BytePlus advises under 600 English words

It has no transparency, layers, masks, upscale or search grounding in this plugin.

## Pricing (checked 2026-12-09)

$0.035 per output image, at 2K or 3K. A set bills every image. Log it with `cost_tracker.py log --count N`.

## Measured behavior

- A person in a home office rendered at 2496x1664 in 36 s.
- A 3-image fox mascot set took 115 s, with the character consistent across all three.
- Matching sets took 85 to 159 s in the blind test.

## When to choose it

Nano Banana 3 is first for matching sets. In the blind test on 2026-12-09 it won all four sets against Seedream 5 Lite and was about 2 times faster (50 to 69 s against 85 to 159 s). Notes from the judge: Seedream drew a patient who looked like the dentist in a storyboard and repeated the walking shot, and it tucked a mascot's feet under the covers. Nano Banana 3 also makes sets: ask for "N separate images, one per scene" and it returns all of them in one call.

Use Seedream 5 Lite as the second opinion: when the user asks for it, wants a second take, or Nano Banana 3 refuses a brief or misses it twice.

## Prompting

Natural language, not keyword lists. Put exact text in double quotes. When editing, say what must not change. For example-based editing, show a before and after pair. Name the use case ("design a logo for a gaming company").

## Authoritative source

- https://replicate.com/bytedance/seedream-5-lite (pinned as `dev-docs/bytedance-seedream-5-lite-llms.md`)
