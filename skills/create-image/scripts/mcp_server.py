#!/usr/bin/env python3
"""Creators Studio -- image MCP server (stdio, stdlib only).

Replaces @ycse/nanobanana-mcp, which hard-codes Gemini model ids Google has
shut down. Tools wrap generate.py and edit.py, so the server, the CLI scripts
and the fallback chain share one request path and one default model.

The model is a free string: a retired id comes back as Google's own error
instead of being silently swapped for another model.

Registered in .claude-plugin/plugin.json (mcpServers), not a root .mcp.json:
Claude Code also reads a root .mcp.json as the project's own MCP config, so
sessions opened inside the repo would start a copy without CLAUDE_PLUGIN_ROOT.
Reads the Google key from
GOOGLE_AI_API_KEY / GOOGLE_API_KEY or ~/.creators-studio/config.json.
"""

import base64
import contextlib
import io
import json
import mimetypes
import sys
from pathlib import Path

import edit
import generate

PLUGIN_JSON = Path(__file__).resolve().parents[3] / ".claude-plugin" / "plugin.json"
# Image models always answer with an image, so descriptions need a text model
# (Nano Banana 2.1 ignored responseModalities ["TEXT"] on 2026-12-07).
DESCRIBE_MODEL = "gemini-4-neon"

# shortcut: chat history lives in this process and grows by one image per turn.
# It is lost when Claude Code restarts the server; reset or rename sessions when
# requests get large (Google accepted 28.6 MB on 2026-12-07).
SESSIONS = {}

_RESOLUTION = {
    "type": "string", "pattern": r"^(512|1K|2K|4K|8K|[1-9][0-9]*x[1-9][0-9]*)$",
    "description": ("1K, 2K, 4K, 8K, or exact pixels such as 1080x1350, up to the 2K budget (about "
                    "2048x2048; use 4K or 8K with aspect_ratio for larger). 8K and exact pixels need "
                    "gemini-nano-banana-3; 512 only on gemini-3.1-flash-image."),
}
_THINKING = {"type": "string", "enum": ["minimal", "medium", "high"],
             "description": "Model default is medium; high helps dense layouts and layer splits."}
_MODEL = {"type": "string", "default": generate.DEFAULT_MODEL, "description": "Any Gemini image model id."}
_IMAGE = {"type": "string", "description": "Absolute path of the image."}
_BACKGROUND = {"type": "string", "enum": list(generate.BACKGROUNDS),
               "description": "transparent returns an RGBA PNG (gemini-nano-banana-3)."}
_FORMAT = {"type": "string", "enum": sorted(generate.OUTPUT_FORMATS),
           "description": "File format. Default JPEG, or PNG when the background is transparent."}
_SAVED = ("Saves under ~/Documents/creators_generated/ and returns `path`, plus `paths` when "
          "several files come back; open them to look at them.")

TOOLS = [
    {
        "name": "generate_image",
        "description": f"Generate a new image with Gemini (Nano Banana). {_SAVED}",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Narrative scene description."},
                "aspect_ratio": {"type": "string", "enum": sorted(generate.VALID_RATIOS), "default": generate.DEFAULT_RATIO},
                "resolution": {**_RESOLUTION, "default": generate.DEFAULT_RESOLUTION},
                "model": _MODEL,
                "reference_images": {"type": "array", "items": {"type": "string"},
                                     "maxItems": generate.MAX_REFERENCE_IMAGES,
                                     "description": "Absolute paths of images that guide style, characters or objects."},
                "thinking": _THINKING,
                "background": _BACKGROUND,
                "output_format": _FORMAT,
                "svg": {"type": "boolean", "default": False,
                        "description": ("Return a layered, editable SVG (named groups, live text) plus a PNG "
                                        "preview. For logos, icons and flat graphics; on a photo it redraws the scene.")},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "chat",
        "description": (
            "Multi-turn image session (Gemini keeps characters and style consistent across turns). "
            "The first message describes the image; later messages change it. Each turn saves a new "
            "file and returns its path. Use a new session name, or reset, for an unrelated subject."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "This turn's instruction."},
                "session": {"type": "string", "default": "default", "description": "Conversation name."},
                "reset": {"type": "boolean", "default": False, "description": "Start the session over."},
                "aspect_ratio": {"type": "string", "enum": sorted(generate.VALID_RATIOS), "default": generate.DEFAULT_RATIO},
                "resolution": {**_RESOLUTION, "default": generate.DEFAULT_RESOLUTION},
                "model": _MODEL,
            },
            "required": ["message"],
        },
    },
    {
        "name": "describe_image",
        "description": (
            "Ask Gemini to describe an image in words (for /create-image reverse). Text only; "
            "no image is generated."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_path": _IMAGE,
                "prompt": {"type": "string", "description": "What to ask about the image."},
                "model": {"type": "string", "default": DESCRIBE_MODEL, "description": "Any Gemini text model id."},
            },
            "required": ["image_path", "prompt"],
        },
    },
    {
        "name": "edit_image",
        "description": (
            "Edit an existing image with a text instruction (Gemini). For iterative refinement, "
            f"edit the previous result again. {_SAVED}"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_path": _IMAGE,
                "prompt": {"type": "string", "description": "What to change, and what to keep exactly the same."},
                "model": _MODEL,
                "reference_images": {"type": "array", "items": {"type": "string"},
                                     "maxItems": generate.MAX_REFERENCE_IMAGES - 1,
                                     "description": "Extra images to draw from (a person, a product, a style)."},
                "mask_path": {"type": "string",
                              "description": ("Binary PNG the size of the image: only white areas may change. "
                                              "Cover the whole object, shadow included.")},
                "aspect_ratio": {"type": "string", "enum": sorted(generate.VALID_RATIOS),
                                 "description": "Leave out to let the model choose; it keeps the input's shape for small edits."},
                "resolution": _RESOLUTION,
                "thinking": _THINKING,
                "background": _BACKGROUND,
                "output_format": _FORMAT,
            },
            "required": ["image_path", "prompt"],
        },
    },
    {
        "name": "cutout_objects",
        "description": (
            "Cut one or more objects out of a photo onto transparent PNGs, one file per object, "
            f"each centred and enlarged (gemini-nano-banana-3). {_SAVED}"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_path": _IMAGE,
                "objects": {"type": "array", "items": {"type": "string"}, "minItems": 1,
                            "description": "One entry per object, e.g. \"the espresso cup with its saucer and steam\"."},
                "resolution": _RESOLUTION,
                "model": _MODEL,
            },
            "required": ["image_path", "objects"],
        },
    },
    {
        "name": "split_layers",
        "description": (
            "Split a photo or design into full-canvas PNG layers: layer 0 is the background with the "
            "named elements removed and filled in, then one transparent layer per element at its "
            f"original position. Stack them in order to rebuild the image (gemini-nano-banana-3). {_SAVED}"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_path": _IMAGE,
                "layers": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 5,
                           "description": "Foreground elements, front-most last, e.g. [\"the cat\", \"the title lettering\"]."},
                "resolution": {**_RESOLUTION, "description": "Leave out to match the input's shape (scaled to the 2K tier if larger), so layers line up."},
                "thinking": _THINKING,
                "model": _MODEL,
            },
            "required": ["image_path", "layers"],
        },
    },
    {
        "name": "upscale_image",
        "description": (
            "Upscale 1 to 14 images to 2K, 4K or 8K while keeping their composition "
            f"(gemini-nano-banana-3). 8K needs a 2K or larger input, so upscale to 2K first. {_SAVED}"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_paths": {"type": "array", "items": {"type": "string"}, "minItems": 1,
                                "maxItems": generate.MAX_REFERENCE_IMAGES},
                "resolution": {"type": "string", "enum": ["2K", "4K", "8K"], "default": "4K"},
                "model": _MODEL,
            },
            "required": ["image_paths"],
        },
    },
]


def _require_image(path):
    """Refuse to upload anything that is not an image (paths come from Claude, so from
    whatever text Claude read)."""
    with open(path, "rb") as f:
        head = f.read(12)
    if not (head[:3] == b"\xff\xd8\xff" or head[:8] == b"\x89PNG\r\n\x1a\n"
            or head[:4] == b"GIF8" or (head[:4] == b"RIFF" and head[8:12] == b"WEBP")):
        raise ValueError(f"Not a JPEG, PNG, WebP or GIF image: {path}")


def describe_image(image_path, prompt, model, api_key):
    """Text answer from a Gemini model about one image."""
    data = Path(image_path).read_bytes()
    mime = mimetypes.guess_type("x" + generate.image_ext(data))[0]
    reply = generate.post_gemini(model, api_key, {"contents": [{"role": "user", "parts": [
        {"text": prompt}, {"inlineData": {"mimeType": mime, "data": base64.b64encode(data).decode("ascii")}}]}]})
    parts = (reply.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    if not text:
        block = reply.get("promptFeedback", {}).get("blockReason", "no text in the reply")
        print(json.dumps({"error": True, "message": f"No description returned: {block}"}))
        sys.exit(1)
    return {"text": text, "model": model, "source": str(image_path)}

EDIT_TOOLS = ("edit_image", "cutout_objects", "split_layers", "upscale_image")


def _edit(name, args, api_key):
    """The image-in tools. Each presets what Google needs for its job, then calls edit.edit_image."""
    opts = {"model": args.get("model") or edit.DEFAULT_MODEL, "api_key": api_key,
            "resolution": args.get("resolution"), "thinking_level": args.get("thinking")}
    if name == "upscale_image":
        paths = args["image_paths"]
        opts["resolution"] = opts["resolution"] or "4K"
        return edit.edit_image(paths[0], None, extra_images=paths[1:], task="upscale", **opts)
    if name in ("cutout_objects", "split_layers"):
        names = args["objects" if name == "cutout_objects" else "layers"]
        if not names:
            raise ValueError("Name at least one object or layer.")
        if name == "cutout_objects":
            return edit.edit_image(args["image_path"], edit.cutout_prompt(names), background="transparent", **opts)
        # Layer 0 must stay opaque: no background setting, PNG so it is lossless.
        opts["resolution"] = edit.layer_size(args["image_path"], opts["resolution"])
        return edit.edit_image(args["image_path"], edit.layers_prompt(names), output_format="png", **opts)
    return edit.edit_image(args["image_path"], args["prompt"], extra_images=args.get("reference_images"),
                           aspect_ratio=args.get("aspect_ratio"), mask=args.get("mask_path"),
                           background=args.get("background"), output_format=args.get("output_format"), **opts)


def _call_tool(name, args):
    """Run a tool. Returns (text, is_error)."""
    api_key = generate.resolve_api_key()
    if not api_key:
        return "No Google API key. Run /create-image setup or set GOOGLE_AI_API_KEY.", True
    captured = io.StringIO()
    try:
        for path in ([args.get("image_path"), args.get("mask_path")] + list(args.get("reference_images") or [])
                     + list(args.get("image_paths") or [])):
            if path:
                _require_image(path)
        # generate.py and edit.py print errors to stdout and exit; stdout is the
        # JSON-RPC channel here, so capture both and turn them into a tool error.
        with contextlib.redirect_stdout(captured):
            if name == "generate_image":
                result = generate.generate_image(
                    prompt=args["prompt"],
                    model=args.get("model") or generate.DEFAULT_MODEL,
                    aspect_ratio=args.get("aspect_ratio") or generate.DEFAULT_RATIO,
                    resolution=args.get("resolution") or generate.DEFAULT_RESOLUTION,
                    api_key=api_key,
                    thinking_level=args.get("thinking"),
                    reference_images=args.get("reference_images") or None,
                    background=args.get("background"),
                    output_format=args.get("output_format"),
                    task="svg" if args.get("svg") else None,
                )
            elif name == "chat":
                session = args.get("session") or "default"
                if args.get("reset"):
                    SESSIONS.pop(session, None)
                result = generate.generate_image(
                    prompt=args["message"],
                    model=args.get("model") or generate.DEFAULT_MODEL,
                    aspect_ratio=args.get("aspect_ratio") or generate.DEFAULT_RATIO,
                    resolution=args.get("resolution") or generate.DEFAULT_RESOLUTION,
                    api_key=api_key,
                    history=SESSIONS.setdefault(session, []),
                )
                result["session"], result["turn"] = session, len(SESSIONS[session]) // 2
            elif name == "describe_image":
                result = describe_image(args["image_path"], args["prompt"],
                                        args.get("model") or DESCRIBE_MODEL, api_key)
            elif name in EDIT_TOOLS:
                result = _edit(name, args, api_key)
            else:
                return f"Unknown tool: {name}", True
    except SystemExit:
        return captured.getvalue().strip() or "The image call failed without a message.", True
    except KeyError as e:
        return f"Missing required argument: {e.args[0]}", True
    except Exception as e:  # a crash here would drop the whole MCP connection
        return f"{type(e).__name__}: {e}", True
    return json.dumps(result, indent=2), False


def handle(msg):
    """Answer one JSON-RPC message. Returns the response dict, or None for notifications."""
    method, msg_id = msg.get("method"), msg.get("id")
    if msg_id is None:
        return None  # notifications/initialized and friends need no answer
    if method == "initialize":
        version = json.loads(PLUGIN_JSON.read_text()).get("version", "0") if PLUGIN_JSON.exists() else "0"
        result = {
            "protocolVersion": msg.get("params", {}).get("protocolVersion", "2025-06-18"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "creators-studio-image", "version": version},
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = msg.get("params", {})
        text, is_error = _call_tool(params.get("name"), params.get("arguments") or {})
        result = {"content": [{"type": "text", "text": text}], "isError": is_error}
    elif method == "ping":
        result = {}
    else:
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def main():
    out = sys.stdout
    # shortcut: one request at a time; a generate call blocks the channel for
    # its 10-60 s. Fine for one Claude Code client; thread it if pings time out.
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            response = handle(json.loads(line))
        except json.JSONDecodeError:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        except Exception as e:  # e.g. a batch array; never let one line end the server
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": f"{type(e).__name__}: {e}"}}
        if response is not None:
            out.write(json.dumps(response) + "\n")
            out.flush()


if __name__ == "__main__":
    main()
