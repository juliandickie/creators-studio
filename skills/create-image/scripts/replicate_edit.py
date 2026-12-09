#!/usr/bin/env python3
"""Creators Studio -- Replicate API Fallback: Image Editing

Edit an image via the Replicate API (default google/nano-banana-3; also
nano-banana-2.1, seedream-5-lite and seedream-5-pro). Uses only Python stdlib.

Usage:
    replicate_edit.py --image path/to/image.png --prompt "make the sky stormy"
                      [--image more.png ...] [--model SLUG] [--aspect-ratio match_input_image]
                      [--resolution 2K] [--output-format png] [--transparent] [--api-key KEY]

v4.12.0: a thin wrapper. replicate_generate.run() builds, submits and saves;
the edited image goes first in image_input.
"""

import argparse
import json

from replicate_generate import _fail, add_common_args, resolve_api_key, run  # noqa: E402  (sibling script)


def main():
    parser = argparse.ArgumentParser(description="Edit images via the Replicate API")
    parser.add_argument("--image", required=True, action="append",
                        help="Input image; repeat for extra references (the first is the one edited)")
    parser.add_argument("--prompt", required=True, help="Edit instruction")
    add_common_args(parser, "match_input_image")
    args = parser.parse_args()

    api_key = resolve_api_key(args.api_key)
    if not api_key:
        _fail("No API key. Set REPLICATE_API_TOKEN env or pass --api-key")
    result = run(args.model, args.prompt, api_key, prefix="banana_edit", image_paths=args.image,
                 aspect_ratio=args.aspect_ratio, resolution=args.resolution,
                 output_format=args.output_format, transparent=args.transparent, thinking=args.thinking)
    result["source"] = args.image[0]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
