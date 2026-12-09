"""Tests for skills/create-image/scripts/mcp_server.py (v4.11.0)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "create-image" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import mcp_server  # noqa: E402


class TestProtocolOverStdio(unittest.TestCase):
    def test_handshake_list_and_errors_keep_stdout_clean(self):
        lines = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "no/such"},
        ]
        stdin = "\n".join(json.dumps(m) for m in lines) + "\nnot json\n[1, 2]\n" + json.dumps(
            {"jsonrpc": "2.0", "id": 9, "method": "ping"}) + "\n"
        out = subprocess.run([sys.executable, str(SCRIPTS / "mcp_server.py")], input=stdin,
                             capture_output=True, text=True, timeout=30).stdout
        replies = [json.loads(l) for l in out.splitlines()]  # every stdout line must be JSON-RPC
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, None, None, 9])  # still alive after [1, 2]
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual({t["name"] for t in replies[1]["result"]["tools"]}, {"generate_image", "edit_image", "chat", "describe_image", "cutout_objects", "split_layers", "upscale_image"})
        self.assertEqual(replies[2]["error"]["code"], -32601)
        self.assertEqual(replies[3]["error"]["code"], -32700)


class TestRegistration(unittest.TestCase):
    """v4.11.1: the server lives in plugin.json, never in a root .mcp.json, which
    Claude Code would also read as project config without CLAUDE_PLUGIN_ROOT."""

    def test_plugin_json_registers_an_existing_script_and_no_root_mcp_json(self):
        root = SCRIPTS.parents[2]
        root_mcp = root / ".mcp.json"  # a developer's own file is fine; ours must not be in it
        self.assertFalse(root_mcp.exists() and "create-image/scripts/mcp_server.py" in root_mcp.read_text())
        server = json.loads((root / ".claude-plugin" / "plugin.json").read_text())["mcpServers"]["image"]
        script = Path(server["args"][0].replace("${CLAUDE_PLUGIN_ROOT}", str(root)))
        self.assertTrue(script.is_file(), script)


class TestToolCall(unittest.TestCase):
    def _call(self, name, arguments):
        msg = {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": name, "arguments": arguments}}
        return mcp_server.handle(msg)["result"]

    def test_script_exit_becomes_tool_error_not_stdout(self):
        def failing(**_):
            print(json.dumps({"error": True, "status": 404, "message": "model not found"}))
            sys.exit(1)
        with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
             mock.patch.object(mcp_server.generate, "generate_image", side_effect=failing), \
             mock.patch("sys.stdout") as real_stdout:
            result = self._call("generate_image", {"prompt": "x", "model": "gone-model"})
        self.assertTrue(result["isError"])
        self.assertIn("model not found", result["content"][0]["text"])
        real_stdout.write.assert_not_called()

    def test_over_budget_exact_size_is_a_clear_tool_error_with_no_api_call(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".jpg") as img, \
             mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
             mock.patch.object(mcp_server.generate, "post_gemini") as post:
            img.write(b"\xff\xd8\xff\xe0fake")
            img.flush()
            for tool, args in (("generate_image", {"prompt": "x"}),
                               ("edit_image", {"image_path": img.name, "prompt": "x"})):
                result = self._call(tool, {**args, "resolution": "3840x2160"})
                self.assertTrue(result["isError"], tool)
                self.assertIn("over the 2K budget", result["content"][0]["text"], tool)
        post.assert_not_called()

    def test_success_returns_path_and_passes_model_through(self):
        fake = mock.Mock(return_value={"path": "/tmp/a.jpg"})
        with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
             mock.patch.object(mcp_server.generate, "generate_image", fake):
            result = self._call("generate_image", {"prompt": "x", "model": "gemini-3-pro-image"})
        self.assertFalse(result["isError"])
        self.assertIn("/tmp/a.jpg", result["content"][0]["text"])
        self.assertEqual(fake.call_args.kwargs["model"], "gemini-3-pro-image")

    def test_chat_keeps_history_per_session_and_reset_clears_it(self):
        def fake(**kw):
            kw["history"] += [{"role": "user"}, {"role": "model", "parts": [{"thoughtSignature": "s"}]}]
            return {"path": "/tmp/c.jpg"}
        mcp_server.SESSIONS.clear()
        with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
             mock.patch.object(mcp_server.generate, "generate_image", side_effect=fake) as gen:
            self._call("chat", {"message": "a fox", "session": "fox"})
            second = self._call("chat", {"message": "now sitting", "session": "fox"})
            self.assertEqual(len(gen.call_args.kwargs["history"]), 4)
            self.assertIn('"turn": 2', second["content"][0]["text"])
            self._call("chat", {"message": "a cat", "session": "fox", "reset": True})
            self.assertEqual(len(mcp_server.SESSIONS["fox"]), 2)

    def test_describe_skips_thoughts_and_reports_blocks(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".png") as f:
            f.write(b"\xff\xd8\xff\xe0jpeg-bytes"); f.flush()
            reply = {"candidates": [{"content": {"parts": [
                {"text": "thinking...", "thought": True}, {"text": "A fox in a scarf."}]}}]}
            with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
                 mock.patch.object(mcp_server.generate, "post_gemini", return_value=reply) as post:
                ok = self._call("describe_image", {"image_path": f.name, "prompt": "describe"})
                sent = post.call_args.args[2]["contents"][0]["parts"][1]["inlineData"]["mimeType"]
            with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
                 mock.patch.object(mcp_server.generate, "post_gemini",
                                   return_value={"promptFeedback": {"blockReason": "SAFETY"}}):
                blocked = self._call("describe_image", {"image_path": f.name, "prompt": "describe"})
        self.assertIn('"text": "A fox in a scarf."', ok["content"][0]["text"])
        self.assertEqual(sent, "image/jpeg")  # sniffed from bytes, not the .png name
        self.assertTrue(blocked["isError"])
        self.assertIn("SAFETY", blocked["content"][0]["text"])

    def test_non_image_files_are_never_uploaded(self):
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".png") as f:
            f.write(b'{"google_ai_api_key": "secret"}'); f.flush()
            with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
                 mock.patch.object(mcp_server.generate, "post_gemini") as post:
                for name, arguments in [("describe_image", {"image_path": f.name, "prompt": "x"}),
                                        ("edit_image", {"image_path": f.name, "prompt": "x"}),
                                        ("generate_image", {"prompt": "x", "reference_images": [f.name]}),
                                        ("upscale_image", {"image_paths": [f.name]})]:
                    result = self._call(name, arguments)
                    self.assertTrue(result["isError"], name)
                    self.assertIn("Not a JPEG", result["content"][0]["text"])
            post.assert_not_called()

    def test_image_in_tools_preset_what_google_needs(self):
        """v4.12.0: cutout, layers and upscale each carry their own fixed settings."""
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".jpg") as f:
            f.write(b"\xff\xd8\xff\xe0jpeg"); f.flush()
            fake = mock.Mock(return_value={"path": "/tmp/a.png"})
            with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value="k"), \
                 mock.patch.object(mcp_server.edit, "edit_image", fake):
                self._call("cutout_objects", {"image_path": f.name, "objects": ["the cup"]})
                self.assertEqual(fake.call_args.kwargs["background"], "transparent")
                self.assertIn("Cut out only the cup", fake.call_args.args[1])
                self._call("split_layers", {"image_path": f.name, "layers": ["the cup", "the spoon"]})
                self.assertEqual(fake.call_args.kwargs["output_format"], "png")
                self.assertNotIn("background", fake.call_args.kwargs)
                self._call("upscale_image", {"image_paths": [f.name, f.name]})
                self.assertEqual((fake.call_args.args[1], fake.call_args.kwargs["task"],
                                  fake.call_args.kwargs["resolution"], fake.call_args.kwargs["extra_images"]),
                                 (None, "upscale", "4K", [f.name]))
                empty = self._call("split_layers", {"image_path": f.name, "layers": []})
        self.assertTrue(empty["isError"])

    def test_missing_key_is_a_clear_error(self):
        with mock.patch.object(mcp_server.generate, "resolve_api_key", return_value=""):
            result = self._call("edit_image", {"image_path": "/tmp/a.jpg", "prompt": "x"})
        self.assertTrue(result["isError"])
        self.assertIn("No Google API key", result["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
