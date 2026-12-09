#!/usr/bin/env python3
"""Creators Studio -- Direct API Fallback: Image Generation

Generate images via Gemini REST API when MCP is unavailable.
Uses only Python stdlib (no pip dependencies).

Usage:
    generate.py --prompt "a cat in space" [--aspect-ratio 16:9] [--resolution 1K|2K|4K|8K|WIDTHxHEIGHT]
                [--model MODEL] [--api-key KEY] [--thinking LEVEL] [--image-only]
                [--background transparent] [--format png] [--task svg]
"""

import argparse
import base64
import http.client
import json
import os
import re
import struct
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

DEFAULT_MODEL = "gemini-nano-banana-3"
DEFAULT_RESOLUTION = "2K"  # Must be uppercase -- lowercase values are silently rejected by the API
DEFAULT_RATIO = "1:1"
OUTPUT_DIR = Path.home() / "Documents" / "creators_generated"
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

VALID_RATIOS = {"1:1", "16:9", "9:16", "4:3", "3:4", "2:3", "3:2",
                "4:5", "5:4", "1:4", "4:1", "1:8", "8:1", "21:9"}
# 512 only on gemini-3.1-flash-image; 8K and exact WIDTHxHEIGHT only on
# gemini-nano-banana-3. Google rejects the wrong pairing with a free HTTP 400.
VALID_RESOLUTIONS = {"512", "1K", "2K", "4K", "8K"}
EXACT_SIZE = re.compile(r"^[1-9]\d*x[1-9]\d*$")
BACKGROUNDS = ("auto", "transparent", "opaque")  # nano-banana-3 only
OUTPUT_FORMATS = {"png": "IMAGE_PNG", "jpeg": "IMAGE_JPEG"}
TASKS = {"upscale": "UPSCALE", "svg": "SVG_LAYERING"}  # nano-banana-3 only


def valid_resolution(resolution):
    return resolution in VALID_RESOLUTIONS or bool(EXACT_SIZE.match(resolution))


# Google accepts an exact size of at most 4096 patches of 32x32 px, each side rounded
# up (the 2K tier), in a shape from 1:8 to 8:1. Probed live 2026-12-09; anything else
# is a free HTTP 400 whose message blames the aspect ratio even when the size is the fault.
PATCH, PATCH_BUDGET = 32, 4096
MAX_SHAPE = 8


def patches(width, height):
    """32x32 px patches Google counts for an exact size, each side rounded up."""
    return -(-width // PATCH) * -(-height // PATCH)


def largest_exact_size(width, height):
    """Largest exact WIDTHxHEIGHT of this shape that Google accepts. Shapes past
    8:1 are clamped to 8:1."""
    ratio = min(max(width, height) / min(width, height), MAX_SHAPE)
    # Size the short side, so a clamped 8:1 stays exact. Patches cover at least
    # the area, so the area budget bounds the short side from above.
    short = int((PATCH_BUDGET * PATCH * PATCH / ratio) ** 0.5) + 1
    while patches(round(short * ratio), short) > PATCH_BUDGET:
        short -= 1
    long_ = round(short * ratio)
    return f"{long_}x{short}" if width >= height else f"{short}x{long_}"


def exact_size_error(resolution):
    """Why Google would refuse this exact WIDTHxHEIGHT, or None (tier names pass)."""
    if not resolution or not EXACT_SIZE.match(resolution):
        return None
    width, height = map(int, resolution.split("x"))
    if max(width, height) > MAX_SHAPE * min(width, height):
        return f"Exact size {resolution} is wider or taller than 8:1. Google accepts exact sizes from 1:8 to 8:1."
    if patches(width, height) > PATCH_BUDGET:
        return (f"Exact size {resolution} is over the 2K budget: Google takes at most {PATCH_BUDGET} "
                f"patches of {PATCH}x{PATCH} px and this needs {patches(width, height)}. Ask for "
                f"{largest_exact_size(width, height)} or smaller, or for a resolution of 4K or 8K "
                f"with --aspect-ratio.")
    return None

# v3.6.3: MIME type detection for --reference-image inputs. Gemini
# image generation accepts PNG/JPEG/WebP/GIF reference images as
# inlineData parts alongside the text prompt. v4.11.0: Nano Banana 2.1
# takes up to 14 (up to 4 characters and 10 objects, per Google's
# image-generation guide). The old cap of 3 predates that model.
MAX_REFERENCE_IMAGES = 14
REFERENCE_MIME_MAP = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def image_ext(data):
    """File extension for image bytes. Gemini returns JPEG, so never assume .png."""
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    if data.lstrip()[:5] in (b"<?xml", b"<svg ", b"<svg>"):
        return ".svg"
    return ".png"


def image_size(data):
    """(width, height) of PNG or JPEG bytes, else None.

    shortcut: reads the stored pixel size and ignores EXIF rotation, so a
    phone JPEG shot in portrait can come back swapped; rotate it first if
    layers must line up.
    """
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    i = 2 if data[:3] == b"\xff\xd8\xff" else len(data)
    while i + 9 < len(data):
        marker = data[i + 1]
        if data[i] != 0xFF or marker == 0xFF:
            i += 1
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):  # start-of-frame
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        else:
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


class GeminiError(Exception):
    """A failed Gemini request. str() is the message; status is the HTTP code or None."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def post_gemini(model, api_key, body, raise_errors=False):
    """POST a generateContent body and return the parsed reply.

    Retries HTTP 429, 500 and 503 up to 3 attempts with backoff. On any other
    failure it prints a JSON error to stdout and exits, like the rest of the
    CLI scripts (mcp_server.py turns that into a tool error). With
    raise_errors=True it raises GeminiError instead, so a batch script can
    record one failed image and carry on with the rest.
    """
    def fail(message, status=None):
        if raise_errors:
            raise GeminiError(message, status)
        print(json.dumps({"error": True, "status": status, "message": message} if status
                         else {"error": True, "message": message}))
        sys.exit(1)

    url = f"{API_BASE}/{model}:generateContent"
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    for attempt in range(3):
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            # Google bills a job the client gave up on; layer splits and 4K/8K at
            # high thinking can take minutes (its guide asks for 300 s or more).
            with urllib.request.urlopen(req, timeout=600) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8") if e.fp else ""
            if e.code in (429, 500, 503) and attempt < 2:
                wait = 2 ** (attempt + 1)
                print(json.dumps({"retry": True, "attempt": attempt + 1, "wait_seconds": wait, "reason": f"http_{e.code}"}), file=sys.stderr)
                time.sleep(wait)
                continue
            if e.code == 400 and "FAILED_PRECONDITION" in error_body:
                fail("Billing not enabled. Enable billing at https://aistudio.google.com/apikey", 400)
            fail(error_body, e.code)
        except urllib.error.URLError as e:
            fail(str(e.reason))
        except TimeoutError:
            fail("No reply from Google within 600 seconds.")
        except (ConnectionError, http.client.HTTPException) as e:
            # Not retried: Google may already have run (and billed) the job.
            fail(f"Connection lost: {e!r}")


def resolve_api_key(cli_key=None):
    """Google key: CLI flag, then GOOGLE_AI_API_KEY / GOOGLE_API_KEY, then config.json."""
    api_key = cli_key or os.environ.get("GOOGLE_AI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key:
        return api_key
    # v4.2.2: canonical config dir (auto-migrates from ~/.banana/ on first call).
    _plugin_root = str(Path(__file__).resolve().parent.parent.parent.parent)
    if _plugin_root not in sys.path:
        sys.path.insert(0, _plugin_root)
    from scripts.paths import config_path as _csd_config  # noqa: E402
    config_path = _csd_config()
    if config_path.exists():
        try:
            with open(config_path) as f:
                return json.load(f).get("google_ai_api_key", "")
        except (json.JSONDecodeError, OSError):
            pass
    return ""


def _read_reference_image(path):
    """Read a reference image and return (base64_string, mime_type).

    Validates the file exists and the extension maps to a supported
    MIME type. Raises SystemExit with a clean JSON error on failure
    so the calling pipeline sees the same error format as other
    validation failures in this script.
    """
    p = Path(path)
    if not p.exists():
        print(json.dumps({"error": True, "message": f"Reference image not found: {path}"}))
        sys.exit(1)
    ext = p.suffix.lower()
    mime = REFERENCE_MIME_MAP.get(ext)
    if not mime:
        print(json.dumps({
            "error": True,
            "message": f"Unsupported reference-image format '{ext}'. Use: {', '.join(sorted(REFERENCE_MIME_MAP))}"
        }))
        sys.exit(1)
    with open(p, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return data, mime


def generate_image(prompt, model, aspect_ratio, resolution, api_key,
                   thinking_level=None, image_only=False,
                   reference_images=None, history=None,
                   background=None, output_format=None, task=None, mask=None,
                   prefix="banana"):
    """Call Gemini API to generate an image.

    v4.12.0 (Nano Banana 3): `background` (auto/transparent/opaque),
    `output_format` (png/jpeg), `task` (upscale/svg) and `mask` (a binary PNG;
    white is editable, the first reference image is the base). `aspect_ratio`
    and `resolution` may be None to let the model match the input image. Every
    final image in the reply is saved: layers, multi-object cutouts and SVG
    plus its PNG preview come back as several parts. `path` is the first file
    and `paths` lists all of them, in the order Google returned them.

    v4.11.0: `history` is an optional list of earlier turns for multi-turn
    editing (the MCP chat tool). It is sent before this turn, and on success
    this turn's user content and the model's full reply are appended to it.
    The reply is kept verbatim, because Gemini 3 image models need their
    thoughtSignature parts back on the next turn.

    v3.6.3: `reference_images` accepts a list of image file paths (up
    to MAX_REFERENCE_IMAGES). Each reference is attached to the request
    as an inlineData part alongside the text prompt. Gemini uses these
    as soft style/content guidance - they're not a strict composition
    lock (use /create-image edit for that), they're a "generate a new image
    informed by these references" nudge. The primary use case is
    cross-shot character/product continuity in video sequences:
    generate a fresh frame that matches the character and wardrobe of
    a previous storyboard frame without locking the composition.
    """
    size_error = exact_size_error(resolution)
    if size_error:
        print(json.dumps({"error": True, "message": size_error}))
        sys.exit(1)
    modalities = ["IMAGE"] if image_only or task else ["TEXT", "IMAGE"]

    # Build the parts list. Text prompt first, then reference images.
    # Ordering matters for Gemini: the text prompt establishes the
    # generation intent, and the reference images provide visual
    # anchors the model can draw from. Upscale takes images only: Google
    # rejects any text part with HTTP 400.
    user_parts = [{"text": prompt}] if prompt else []
    if mask and not reference_images:
        print(json.dumps({"error": True, "message": "A mask needs the image it applies to."}))
        sys.exit(1)
    if reference_images:
        if len(reference_images) > MAX_REFERENCE_IMAGES:
            print(json.dumps({
                "error": True,
                "message": (
                    f"Too many reference images ({len(reference_images)}). "
                    f"Maximum is {MAX_REFERENCE_IMAGES}."
                ),
            }))
            sys.exit(1)
        for i, ref_path in enumerate(reference_images):
            b64, mime = _read_reference_image(ref_path)
            part = {"inlineData": {"mimeType": mime, "data": b64}}
            if mask and i == 0:
                part["imageMetadata"] = {"referenceType": "BASE_IMAGE"}
            user_parts.append(part)
        if mask:
            b64, mime = _read_reference_image(mask)
            user_parts.append({"inlineData": {"mimeType": mime, "data": b64},
                               "imageMetadata": {"referenceType": "MASK"}})

    image_config = {
        "aspectRatio": aspect_ratio,
        "imageSize": resolution,
        "background": background.upper() if background else None,
        "task": TASKS[task] if task else None,
    }
    generation_config = {"responseModalities": modalities}
    if any(image_config.values()):
        generation_config["imageConfig"] = {k: v for k, v in image_config.items() if v}
    if output_format:
        generation_config["responseFormat"] = {"image": {"mimeType": OUTPUT_FORMATS[output_format]}}
    if thinking_level:
        generation_config["thinkingConfig"] = {"thinkingLevel": thinking_level}
    body = {
        "contents": (history or []) + [{"role": "user", "parts": user_parts}],
        "generationConfig": generation_config,
    }

    result = post_gemini(model, api_key, body)

    # Extract images from response
    candidates = result.get("candidates", [])
    if not candidates:
        finish_reason = result.get("promptFeedback", {}).get("blockReason", "UNKNOWN")
        print(json.dumps({"error": True, "message": f"No candidates returned. Reason: {finish_reason}"}))
        sys.exit(1)

    # Thought parts can hold interim draft images; only final parts are output.
    parts = [p for p in candidates[0].get("content", {}).get("parts", []) if not p.get("thought")]
    images = [base64.b64decode(p["inlineData"]["data"]) for p in parts if "inlineData" in p]
    text_response = "".join(p["text"] for p in parts if "text" in p)

    if not images:
        finish_reason = candidates[0].get("finishReason", "UNKNOWN")
        print(json.dumps({"error": True, "message": f"No image in response. finishReason: {finish_reason}"}))
        sys.exit(1)

    if history is not None:
        history += [{"role": "user", "parts": user_parts}, candidates[0]["content"]]

    # Save images
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    paths = []
    for i, image_bytes in enumerate(images):
        suffix = f"_{i}" if len(images) > 1 else ""
        output_path = (OUTPUT_DIR / f"{prefix}_{timestamp}{suffix}{image_ext(image_bytes)}").resolve()
        output_path.write_bytes(image_bytes)
        paths.append(str(output_path))

    result_dict = {
        "path": paths[0],
        "model": model,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "text": text_response,
    }
    if len(paths) > 1:
        result_dict["paths"] = paths
    if reference_images:
        result_dict["reference_images"] = list(reference_images)
        result_dict["reference_count"] = len(reference_images)
    return result_dict


def main():
    parser = argparse.ArgumentParser(description="Generate images via Gemini REST API")
    parser.add_argument("--prompt", required=True, help="Image generation prompt")
    parser.add_argument("--aspect-ratio", default=DEFAULT_RATIO, help=f"Aspect ratio (default: {DEFAULT_RATIO})")
    parser.add_argument("--resolution", default=DEFAULT_RESOLUTION, help=f"1K, 2K, 4K, 8K or exact WIDTHxHEIGHT such as 1080x1350, up to the 2K budget of about 2048x2048 (8K and exact sizes need gemini-nano-banana-3; 512 only on gemini-3.1-flash-image; default: {DEFAULT_RESOLUTION})")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model ID (default: {DEFAULT_MODEL})")
    parser.add_argument("--api-key", default=None, help="Google AI API key (or set GOOGLE_AI_API_KEY env)")
    parser.add_argument("--thinking", default=None, choices=["minimal", "medium", "high"], help="Thinking level (medium needs gemini-nano-banana-3 or 2.1)")
    parser.add_argument("--image-only", action="store_true", help="Return image only (no text)")
    parser.add_argument("--background", default=None, choices=BACKGROUNDS, help="transparent returns an RGBA PNG (gemini-nano-banana-3)")
    parser.add_argument("--format", dest="output_format", default=None, choices=sorted(OUTPUT_FORMATS), help="Output file format (default: JPEG, or PNG when transparent)")
    parser.add_argument("--task", default=None, choices=["svg"], help="svg: a layered, editable SVG plus a PNG preview (gemini-nano-banana-3)")
    parser.add_argument(
        "--reference-image", nargs="+", default=None,
        help=(
            "v3.6.3+: up to 14 reference image paths that guide the "
            "generation as soft style/content anchors. Attached as "
            "inlineData parts alongside the text prompt. Use for "
            "cross-shot character continuity (e.g. regenerate a "
            "frame that matches a previous storyboard shot's "
            "character and wardrobe). This is different from "
            "/create-image edit - use edit.py when you want to modify an "
            "existing image; use --reference-image when you want to "
            "generate a fresh image informed by references."
        ),
    )

    args = parser.parse_args()

    if args.aspect_ratio not in VALID_RATIOS:
        print(json.dumps({"error": True, "message": f"Invalid aspect ratio '{args.aspect_ratio}'. Valid: {sorted(VALID_RATIOS)}"}))
        sys.exit(1)

    if not valid_resolution(args.resolution):
        print(json.dumps({"error": True, "message": f"Invalid resolution '{args.resolution}'. Valid: {sorted(VALID_RESOLUTIONS)} or WIDTHxHEIGHT"}))
        sys.exit(1)

    api_key = resolve_api_key(args.api_key)
    if not api_key:
        print(json.dumps({"error": True, "message": "No API key. Run /create-image setup, set GOOGLE_AI_API_KEY env, or pass --api-key"}))
        sys.exit(1)

    # v3.6.3: validate reference image count early so the error fires
    # before any API calls instead of mid-request.
    if args.reference_image and len(args.reference_image) > MAX_REFERENCE_IMAGES:
        print(json.dumps({
            "error": True,
            "message": (
                f"Too many --reference-image paths ({len(args.reference_image)}). "
                f"Maximum is {MAX_REFERENCE_IMAGES}."
            ),
        }))
        sys.exit(1)

    result = generate_image(
        prompt=args.prompt,
        model=args.model,
        aspect_ratio=args.aspect_ratio,
        resolution=args.resolution,
        api_key=api_key,
        thinking_level=args.thinking,
        image_only=args.image_only,
        reference_images=args.reference_image,
        background=args.background,
        output_format=args.output_format,
        task=args.task,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
