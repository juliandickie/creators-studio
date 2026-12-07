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

TOOLS = [
    {
        "name": "generate_image",
        "description": (
            "Generate a new image with Gemini (Nano Banana) and save it under "
            "~/Documents/creators_generated/. Returns the saved file path; open it to look at it."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Narrative scene description."},
                "aspect_ratio": {"type": "string", "enum": sorted(generate.VALID_RATIOS), "default": generate.DEFAULT_RATIO},
                "resolution": {"type": "string", "enum": sorted(generate.VALID_RESOLUTIONS), "default": generate.DEFAULT_RESOLUTION,
                               "description": "512 only on gemini-3.1-flash-image."},
                "model": {"type": "string", "default": generate.DEFAULT_MODEL,
                          "description": "Any Gemini image model id."},
                "reference_images": {"type": "array", "items": {"type": "string"},
                                     "maxItems": generate.MAX_REFERENCE_IMAGES,
                                     "description": "Absolute paths of images that guide style, characters or objects."},
                "thinking": {"type": "string", "enum": ["minimal", "medium", "high"],
                             "description": "medium only on gemini-nano-banana-2.1."},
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
                "resolution": {"type": "string", "enum": sorted(generate.VALID_RESOLUTIONS), "default": generate.DEFAULT_RESOLUTION},
                "model": {"type": "string", "default": generate.DEFAULT_MODEL, "description": "Any Gemini image model id."},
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
                "image_path": {"type": "string", "description": "Absolute path of the image."},
                "prompt": {"type": "string", "description": "What to ask about the image."},
                "model": {"type": "string", "default": DESCRIBE_MODEL, "description": "Any Gemini text model id."},
            },
            "required": ["image_path", "prompt"],
        },
    },
    {
        "name": "edit_image",
        "description": (
            "Edit an existing image with a text instruction (Gemini). Saves the result as a new file "
            "and returns its path. For iterative refinement, edit the previous result again."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "image_path": {"type": "string", "description": "Absolute path of the image to edit."},
                "prompt": {"type": "string", "description": "What to change."},
                "model": {"type": "string", "default": edit.DEFAULT_MODEL, "description": "Any Gemini image model id."},
            },
            "required": ["image_path", "prompt"],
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


def _call_tool(name, args):
    """Run a tool. Returns (text, is_error)."""
    api_key = generate.resolve_api_key()
    if not api_key:
        return "No Google API key. Run /create-image setup or set GOOGLE_AI_API_KEY.", True
    captured = io.StringIO()
    try:
        for path in [args.get("image_path")] + list(args.get("reference_images") or []):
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
            elif name == "edit_image":
                result = edit.edit_image(
                    image_path=args["image_path"],
                    prompt=args["prompt"],
                    model=args.get("model") or edit.DEFAULT_MODEL,
                    api_key=api_key,
                )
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
