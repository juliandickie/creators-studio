#!/usr/bin/env python3
"""Creators Studio -- Replicate API Backend: Image Generation

Generate images via the Replicate API. Default model google/nano-banana-3;
also google/nano-banana-2.1, bytedance/seedream-5-lite and
bytedance/seedream-5-pro. Uses only Python stdlib (no pip dependencies).

Usage:
    replicate_generate.py --prompt "a cat in space" [--model SLUG] [--aspect-ratio 16:9]
                          [--resolution 2K] [--output-format png] [--image-input img.png]
                          [--transparent] [--thinking minimal] [--max-images 4]
                          [--google-search] [--image-search] [--api-key KEY]

v4.12.0: one request path for every Replicate image model. MODELS holds each
model's input names and allowed values, read from its Replicate schema on
2026-12-09. replicate_edit.py calls run() with the image to edit.
"""

import argparse
import base64
import json
import mimetypes
import os
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

from generate import image_ext  # noqa: E402  (sibling script)

DEFAULT_MODEL = "google/nano-banana-3"
DEFAULT_RESOLUTION = "2K"
DEFAULT_RATIO = "1:1"
DEFAULT_FORMAT = "png"
OUTPUT_DIR = Path.home() / "Documents" / "creators_generated"
API_BASE = "https://api.replicate.com/v1/models"
# Replicate bills a prediction the client stopped waiting for; Seedream sets
# took up to 160 s on 2026-12-09.
POLL_TIMEOUT = 600  # seconds

# v3.8.1: User-Agent for Replicate API. Cloudflare's edge rules reject
# the default Python-urllib/3.x user agent on some endpoints (HTTP 403
# error 1010 - observed on /v1/account during v3.8.0 work on the video
# side). Deliberately duplicated from _replicate_backend.REPLICATE_USER_AGENT
# (no cross-skill import to avoid sys.path gymnastics).
REPLICATE_USER_AGENT = "creators-studio/3.8.1 (+https://github.com/juliandickie/creators-studio)"

_GEMINI_RATIOS = {"1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"}
_SEEDREAM_RATIOS = {"1:1", "4:3", "3:4", "16:9", "9:16", "3:2", "2:3", "21:9"}
# size: the input name for resolution. jpeg: how the model spells JPEG.
# extras: the optional flags this model takes.
MODELS = {
    "google/nano-banana-3": {
        "size": "resolution", "sizes": {"1K", "2K", "4K", "8K"}, "ratios": _GEMINI_RATIOS,
        "jpeg": "jpg", "max_inputs": 14, "extras": {"transparent", "thinking"},
    },
    "google/nano-banana-2.1": {
        "size": "resolution", "sizes": {"1K", "2K", "4K"},
        "ratios": _GEMINI_RATIOS | {"1:4", "4:1", "1:8", "8:1"},
        "jpeg": "jpg", "max_inputs": 14, "extras": {"google_search", "image_search"},
    },
    "bytedance/seedream-5-lite": {
        "size": "size", "sizes": {"2K", "3K"}, "ratios": _SEEDREAM_RATIOS,
        "jpeg": "jpeg", "max_inputs": 14, "extras": {"max_images"},
    },
    "bytedance/seedream-5-pro": {
        "size": "size", "sizes": {"1K", "2K"}, "ratios": _SEEDREAM_RATIOS,  # 1.5K is layer mode only
        "jpeg": "jpeg", "max_inputs": 10, "extras": set(),
    },
}
FLAG_NAMES = {"transparent": "--transparent", "thinking": "--thinking", "max_images": "--max-images",
              "google_search": "--google-search", "image_search": "--image-search"}


def _fail(message, **extra):
    print(json.dumps({"error": True, "message": message, **extra}))
    sys.exit(1)


def _load_config_token():
    """Try to read replicate_api_token from the canonical config file."""
    # v4.2.2: canonical config dir (auto-migrates from ~/.banana/ on first call).
    _plugin_root = str(Path(__file__).resolve().parent.parent.parent.parent)
    if _plugin_root not in sys.path:
        sys.path.insert(0, _plugin_root)
    from scripts.paths import config_path as _csd_config  # noqa: E402
    config_path = _csd_config()
    if config_path.is_file():
        try:
            with open(config_path, "r") as f:
                return json.load(f).get("replicate_api_token")
        except (json.JSONDecodeError, OSError):
            pass
    return None


def resolve_api_key(cli_key):
    """Resolve API key: CLI arg > env var > config file."""
    return cli_key or os.environ.get("REPLICATE_API_TOKEN") or _load_config_token()


def _encode_image(path):
    """Read an image file and return a data URI string."""
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        _fail(f"Image file not found: {path}")
    mime, _ = mimetypes.guess_type(str(p))
    if not mime or not mime.startswith("image/"):
        mime = "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def _api_request(url, api_key, method="GET", body=None):
    """Make an authenticated request to the Replicate API."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": REPLICATE_USER_AGENT,
    }
    data = json.dumps(body).encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def create_prediction(model, inputs, api_key):
    """Create a prediction on Replicate and poll until it finishes."""
    url = f"{API_BASE}/{model}/predictions"
    prediction = None
    for attempt in range(3):
        try:
            prediction = _api_request(url, api_key, method="POST", body={"input": inputs})
            break
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8") if e.fp else ""
            if e.code == 429 and attempt < 2:
                wait = 2 ** (attempt + 1)
                print(json.dumps({"retry": True, "attempt": attempt + 1, "wait_seconds": wait, "reason": "rate_limited"}), file=sys.stderr)
                time.sleep(wait)
                continue
            if e.code == 422:
                _fail(f"Invalid input: {error_body}", status=422)
            _fail(error_body, status=e.code)
        except urllib.error.URLError as e:
            _fail(str(e.reason))

    poll_url = (prediction or {}).get("urls", {}).get("get")
    if not poll_url:
        _fail("No polling URL in prediction response")
    start_time = time.time()
    while time.time() - start_time < POLL_TIMEOUT:
        try:
            status_resp = _api_request(poll_url, api_key)
        except urllib.error.HTTPError as e:
            if e.code < 500:  # a real error, such as a bad token
                _fail(f"Poll error: {e.read().decode('utf-8') if e.fp else ''}", status=e.code)
            time.sleep(2)  # the prediction keeps running (and billing); keep asking
            continue
        except OSError:  # network errors and read timeouts: retry until POLL_TIMEOUT
            time.sleep(2)
            continue
        status = status_resp.get("status")
        if status == "succeeded":
            return status_resp
        if status in ("failed", "canceled", "aborted"):
            _fail(f"Prediction {status}: {status_resp.get('error') or 'no reason given'}")
        time.sleep(2)
    _fail(f"Prediction timed out after {POLL_TIMEOUT} seconds: {poll_url}")


def build_inputs(model, prompt, image_paths=(), aspect_ratio=DEFAULT_RATIO, resolution=DEFAULT_RESOLUTION,
                 output_format=DEFAULT_FORMAT, transparent=False, thinking=None, max_images=None,
                 google_search=False, image_search=False):
    """Map the plugin's flags onto one model's Replicate inputs. Validates first, so a
    wrong value fails here for free instead of in a paid prediction."""
    spec = MODELS.get(model)
    if not spec:
        _fail(f"Unknown Replicate image model '{model}'. Known: {sorted(MODELS)}")
    if resolution not in spec["sizes"]:
        _fail(f"{model} takes resolution {sorted(spec['sizes'])}, not '{resolution}'")
    if aspect_ratio != "match_input_image" and aspect_ratio not in spec["ratios"]:
        _fail(f"{model} takes aspect ratio {sorted(spec['ratios'])} or match_input_image, not '{aspect_ratio}'")
    if output_format not in ("png", "jpg", "jpeg"):
        _fail(f"Output format must be png or jpg, not '{output_format}'")
    if len(image_paths) > spec["max_inputs"]:
        _fail(f"{model} takes at most {spec['max_inputs']} input images")
    requested = {"transparent": transparent, "thinking": thinking, "max_images": max_images,
                 "google_search": google_search, "image_search": image_search}
    unsupported = [FLAG_NAMES[k] for k, v in requested.items() if v and k not in spec["extras"]]
    if unsupported:
        _fail(f"{model} does not support {', '.join(unsupported)}")

    inputs = {
        "prompt": prompt,
        "image_input": [_encode_image(p) for p in image_paths],
        "aspect_ratio": aspect_ratio,
        spec["size"]: resolution,
        "output_format": "png" if output_format == "png" else spec["jpeg"],
    }
    if transparent:
        inputs["transparent_background"] = True
    if thinking:
        inputs["thinking_level"] = thinking
    if max_images:
        inputs.update(sequential_image_generation="auto", max_images=max_images)
    if google_search:
        inputs["google_search"] = True
    if image_search:
        inputs["image_search"] = True
    return inputs


def download_images(output, prefix="banana"):
    """Save every output URL (a string or a list) under OUTPUT_DIR, named by real format."""
    urls = [output] if isinstance(output, str) else list(output or [])
    if not urls or not all(isinstance(u, str) and u.startswith("http") for u in urls):
        _fail(f"Unexpected output format: {output}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    paths = []
    for i, url in enumerate(urls):
        try:
            with urllib.request.urlopen(urllib.request.Request(url), timeout=120) as resp:
                data = resp.read()
        except OSError as e:  # URLError, HTTPError and timeouts are all OSError
            # The prediction is already paid for; Replicate keeps the files about an hour.
            _fail(f"Download failed ({e}). Fetch the outputs by hand: {urls}", saved=paths)
        suffix = f"_{i}" if len(urls) > 1 else ""
        path = (OUTPUT_DIR / f"{prefix}_{timestamp}{suffix}{image_ext(data)}").resolve()
        path.write_bytes(data)
        paths.append(str(path))
    return paths


def run(model, prompt, api_key, prefix="banana", **options):
    """Build, submit, wait and download. Returns the plugin's usual result dict."""
    inputs = build_inputs(model, prompt, **options)
    result = create_prediction(model, inputs, api_key)
    paths = download_images(result.get("output"), prefix)
    out = {"path": paths[0], "model": model, "aspect_ratio": inputs["aspect_ratio"],
           "resolution": options.get("resolution", DEFAULT_RESOLUTION), "backend": "replicate"}
    if len(paths) > 1:
        out["paths"] = paths
    return out


def add_common_args(parser, default_ratio):
    parser.add_argument("--model", default=DEFAULT_MODEL, choices=sorted(MODELS),
                        help=f"Replicate model (default: {DEFAULT_MODEL})")
    parser.add_argument("--aspect-ratio", default=default_ratio, help=f"Aspect ratio (default: {default_ratio})")
    parser.add_argument("--resolution", default=DEFAULT_RESOLUTION,
                        help="nano-banana-3: 1K-8K; 2.1: 1K-4K; seedream-5-lite: 2K, 3K; seedream-5-pro: 1K, 2K (default: 2K)")
    parser.add_argument("--output-format", default=DEFAULT_FORMAT, help="png or jpg (default: png)")
    parser.add_argument("--transparent", action="store_true", help="Transparent PNG (nano-banana-3)")
    parser.add_argument("--thinking", choices=["minimal", "high"], help="nano-banana-3 only")
    parser.add_argument("--api-key", default=None, help="Replicate API token (or set REPLICATE_API_TOKEN env)")


def main():
    parser = argparse.ArgumentParser(description="Generate images via the Replicate API")
    parser.add_argument("--prompt", required=True, help="Image generation prompt")
    parser.add_argument("--image-input", action="append", default=[],
                        help="Path to a reference image (repeat for more)")
    add_common_args(parser, DEFAULT_RATIO)
    parser.add_argument("--max-images", type=int, choices=range(1, 16), metavar="1-15",
                        help="seedream-5-lite: a matching set of up to 15 images in one call")
    parser.add_argument("--google-search", action="store_true", help="Web search grounding (nano-banana-2.1)")
    parser.add_argument("--image-search", action="store_true", help="Image search grounding (nano-banana-2.1)")
    args = parser.parse_args()

    api_key = resolve_api_key(args.api_key)
    if not api_key:
        _fail("No API key. Set REPLICATE_API_TOKEN env or pass --api-key")
    result = run(args.model, args.prompt, api_key, image_paths=args.image_input,
                 aspect_ratio=args.aspect_ratio, resolution=args.resolution,
                 output_format=args.output_format, transparent=args.transparent,
                 thinking=args.thinking, max_images=args.max_images,
                 google_search=args.google_search, image_search=args.image_search)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
