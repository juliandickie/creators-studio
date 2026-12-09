#!/usr/bin/env python3
"""Creators Studio -- Direct API Fallback: Image Editing

Edit images via Gemini REST API when MCP is unavailable.
Uses only Python stdlib (no pip dependencies).

Usage:
    edit.py --image path/to/image.png --prompt "make the sky stormy"
            [--image more.png ...] [--model MODEL] [--api-key KEY]
            [--resolution 2K] [--aspect-ratio 4:3] [--thinking LEVEL]
            [--background transparent] [--format png] [--mask mask.png]
    edit.py --image photo.jpg --cutout "the espresso cup" "the spoon"
    edit.py --image photo.jpg --layers "the espresso cup and saucer" "the spoon"
    edit.py --image photo.jpg --task upscale --resolution 4K
    edit.py --image logo.png --task svg --prompt "rebuild this logo as clean vectors"

v4.12.0: one request path. edit_image() hands its images to
generate.generate_image(), which builds every request and saves every image
part in the reply. The cutout, layers, mask, upscale and svg options need
gemini-nano-banana-3; other models reject them with a free HTTP 400.
"""

import argparse
import json
import sys
from pathlib import Path

from generate import (BACKGROUNDS, DEFAULT_MODEL, MAX_SHAPE, OUTPUT_FORMATS,  # noqa: E402  (sibling script)
                      PATCH_BUDGET, TASKS, VALID_RATIOS, generate_image, image_size,
                      largest_exact_size, patches, resolve_api_key, valid_resolution)


def cutout_prompt(objects):
    """Google's object-segmentation wording: one transparent PNG per object."""
    if len(objects) == 1:
        return f"Cut out only {objects[0]}, keeping its fine edges. Remove everything else."
    listed = "; ".join(f"({i}) {o}" for i, o in enumerate(objects, 1))
    return (f"Extract these {len(objects)} objects from this image as {len(objects)} separate images, "
            f"in this order, each isolated on a transparent background: {listed}.")


def layers_prompt(layers):
    """Google's layer-decomposition wording: an inpainted background, then one
    full-canvas transparent layer per named element at its original position."""
    named = ", ".join(f"({i}) {name} isolated at its exact original position and size on a "
                      f"transparent background" for i, name in enumerate(layers, 2))
    return (f"Decompose this image into {len(layers) + 1} separate full-canvas registered layers, "
            "keeping every element at its EXACT original pixel coordinates and scale (do not "
            "re-center, enlarge, or crop any layer): (1) the clean, fully inpainted background "
            f"with {', '.join(layers)} removed, {named}.")


def layer_size(image_path, resolution=None):
    """Layers must line up with the source, so ask for its exact shape. Google
    refuses exact sizes over the 2K tier, so larger sources are scaled down to
    the largest size of the same shape it accepts."""
    if resolution:
        return resolution
    size = image_size(Path(image_path).expanduser().read_bytes())
    if not size:
        return None
    width, height = size
    if patches(width, height) <= PATCH_BUDGET or max(width, height) > MAX_SHAPE * min(width, height):
        return f"{width}x{height}"  # as is: Google takes it, or exact_size_error names the bad shape
    return largest_exact_size(width, height)


def edit_image(image_path, prompt, model, api_key, extra_images=None, aspect_ratio=None,
               resolution=None, **options):
    """Edit one image (plus up to 13 extra reference images) with a text instruction.

    `options` go straight to generate_image: thinking_level, background,
    output_format, task, mask. With no aspect_ratio the model matches the input.
    """
    images = [str(Path(p).expanduser().resolve()) for p in [image_path] + list(extra_images or [])]
    result = generate_image(prompt, model, aspect_ratio, resolution, api_key,
                            reference_images=images, prefix="banana_edit", **options)
    result["source"] = images[0]
    return result


def main():
    parser = argparse.ArgumentParser(description="Edit images via Gemini REST API")
    parser.add_argument("--image", required=True, action="append",
                        help="Input image; repeat for extra references (the first is the one edited)")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--prompt", help="Edit instruction")
    what.add_argument("--cutout", nargs="+", metavar="OBJECT",
                      help="Cut these objects out onto transparent PNGs, one file per object")
    what.add_argument("--layers", nargs="+", metavar="ELEMENT",
                      help="Split into a clean background plus one transparent layer per element")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model ID (default: {DEFAULT_MODEL})")
    parser.add_argument("--api-key", default=None, help="Google AI API key (or set GOOGLE_AI_API_KEY env)")
    parser.add_argument("--resolution", default=None, help="1K, 2K, 4K, 8K or WIDTHxHEIGHT (default: the model's own)")
    parser.add_argument("--aspect-ratio", default=None, help="Output ratio (default: match the input image)")
    parser.add_argument("--thinking", default=None, choices=["minimal", "medium", "high"],
                        help="Thinking level; high helps dense layer splits")
    parser.add_argument("--background", default=None, choices=BACKGROUNDS)
    parser.add_argument("--format", dest="output_format", default=None, choices=sorted(OUTPUT_FORMATS))
    parser.add_argument("--mask", default=None,
                        help="Binary PNG the size of the image: only white areas may change")
    parser.add_argument("--task", default=None, choices=sorted(TASKS),
                        help="upscale: images only, no prompt (8K needs a 2K or larger input); svg: layered SVG")
    args = parser.parse_args()

    prompt, background, output_format = args.prompt, args.background, args.output_format
    if args.cutout:
        prompt, background = cutout_prompt(args.cutout), background or "transparent"
    elif args.layers:
        # Layer 0 must stay opaque, so no background; PNG keeps it lossless too.
        prompt, output_format = layers_prompt(args.layers), output_format or "png"
        args.resolution = layer_size(args.image[0], args.resolution)
    if args.task == "upscale" and prompt:
        parser.error("--task upscale takes images only; Google rejects a prompt with HTTP 400")
    if not prompt and args.task != "upscale":
        parser.error("one of --prompt, --cutout or --layers is required")
    if args.aspect_ratio and args.aspect_ratio not in VALID_RATIOS:
        parser.error(f"invalid --aspect-ratio; valid: {sorted(VALID_RATIOS)}")
    if args.resolution and not valid_resolution(args.resolution):
        parser.error("invalid --resolution; use 1K, 2K, 4K, 8K or WIDTHxHEIGHT")

    api_key = resolve_api_key(args.api_key)
    if not api_key:
        print(json.dumps({"error": True, "message": "No API key. Run /create-image setup, set GOOGLE_AI_API_KEY env, or pass --api-key"}))
        sys.exit(1)

    result = edit_image(
        image_path=args.image[0],
        extra_images=args.image[1:],
        prompt=prompt,
        model=args.model,
        api_key=api_key,
        aspect_ratio=args.aspect_ratio,
        resolution=args.resolution,
        thinking_level=args.thinking,
        background=background,
        output_format=output_format,
        mask=args.mask,
        task=args.task,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
