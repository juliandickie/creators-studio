"""video_generate.py end to end, with every HTTP call and the cost log faked.

Each test runs the real main() and reads the request body that would have gone out,
because the faults here were settings accepted on the command line and never sent.
"""

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "create-video" / "scripts" / "video_generate.py"
spec = importlib.util.spec_from_file_location("video_generate", SCRIPT)
vg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vg)

PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489")


class _Resp(io.BytesIO):
    status = 201
    headers: dict = {}


class VideoGenerateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.sent = []
        self.cost = None

    def _urlopen(self, request, timeout=None):
        url = request if isinstance(request, str) else request.full_url
        data = None if isinstance(request, str) else request.data
        if data:
            self.sent.append(json.loads(data))
        if url.startswith("https://delivery/"):
            return _Resp(b"MP4")
        if "generativelanguage" in url:
            return _Resp(json.dumps({"name": "models/x/operations/1", "done": True, "response": {
                "generateVideoResponse": {"generatedSamples": [
                    {"video": {"bytesBase64Encoded": "TVA0", "encodedVideo": "TVA0"}}]}}}).encode())
        return _Resp(json.dumps({"id": "p1", "status": "succeeded", "output": "https://delivery/v.mp4",
                                 "urls": {"get": "https://api.replicate.com/v1/predictions/p1"}}).encode())

    def run_main(self, *argv):
        """Return (exit code, result JSON or None, stderr)."""
        def fake_run(cmd, **kw):
            self.cost = cmd
            return mock.Mock(returncode=0)

        out, err = io.StringIO(), io.StringIO()
        args = ["video_generate.py", "--prompt", "p", "--output", str(self.dir),
                "--replicate-key", "r8_test", "--api-key", "g_test", *argv]
        with mock.patch("urllib.request.urlopen", self._urlopen), \
                mock.patch.object(vg.subprocess, "run", fake_run), \
                mock.patch.object(vg.time, "sleep"), \
                mock.patch.object(sys, "argv", args), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = 0
            try:
                vg.main()
            except SystemExit as e:
                code = e.code or 0
        text = out.getvalue()
        return code, (json.loads(text) if code == 0 else None), text + err.getvalue()

    def cost_arg(self, name):
        return self.cost[self.cost.index(name) + 1]

    # gap 9 - settings accepted and never sent
    def test_veo_on_replicate_sends_resolution(self):
        for model in ("google/veo-3.1", "google/veo-3.1-fast", "google/veo-3.1-lite"):
            self.sent.clear()
            code, result, err = self.run_main("--model", model, "--resolution", "720p")
            self.assertEqual(code, 0, err)
            self.assertEqual(self.sent[0]["input"]["resolution"], "720p", model)

    def test_veo_on_replicate_refuses_4k_before_any_call(self):
        for model in ("google/veo-3.1", "google/veo-3.1-fast"):
            code, _, err = self.run_main("--model", model, "--resolution", "4K")
            self.assertNotEqual(code, 0)
            self.assertIn("veo-3.1-generate-preview", err)
            self.assertEqual(self.sent, [])

    def test_veo_on_replicate_sends_first_and_last_frame_under_its_own_names(self):
        frame = self.dir / "f.png"
        frame.write_bytes(PNG)
        code, _, err = self.run_main("--model", "google/veo-3.1-fast",
                                     "--first-frame", str(frame), "--last-frame", str(frame))
        self.assertEqual(code, 0, err)
        body = self.sent[0]["input"]
        self.assertTrue(body["image"].startswith("data:image/png"))
        self.assertTrue(body["last_frame"].startswith("data:image/png"))
        self.assertFalse({"start_image", "end_image"} & set(body))

    def test_gemini_api_sends_the_resolution_even_when_it_is_the_default(self):
        code, _, err = self.run_main("--model", "veo-3.1-generate-preview")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.sent[0]["parameters"]["resolution"], "1080p")
        self.sent.clear()
        self.run_main("--model", "veo-3.1-generate-preview", "--resolution", "4K")
        self.assertEqual(self.sent[0]["parameters"]["resolution"], "4k")

    def test_1080p_below_8_seconds_is_720p_and_says_so(self):
        for model in ("veo-3.1-generate-preview", "google/veo-3.1-lite"):
            self.sent.clear()
            code, result, err = self.run_main("--model", model, "--duration", "4")
            self.assertEqual(code, 0, err)
            self.assertEqual(result["resolution"], "720p")
            self.assertEqual(self.cost_arg("--resolution"), "720p")
            self.assertIn("resolution_downgraded", err)
        code, _, err = self.run_main("--model", "veo-3.1-generate-preview",
                                     "--duration", "4", "--resolution", "4K")
        self.assertNotEqual(code, 0)
        self.assertIn("8 seconds", err)

    # gap 2
    def test_no_audio(self):
        for model, field in (("kwaivgi/kling-v3-video", "generate_audio"),
                             ("google/veo-3.1-fast", "generate_audio"),
                             ("pixverse/pixverse-v6", "generate_audio_switch")):
            self.sent.clear()
            code, result, err = self.run_main("--model", model, "--no-audio")
            self.assertEqual(code, 0, err)
            self.assertIs(self.sent[0]["input"][field], False, model)
            self.assertIs(result["audio"], False)
            self.assertEqual(self.cost_arg("--audio-enabled"), "false")

    def test_audio_stays_on_by_default(self):
        code, result, err = self.run_main()
        self.assertEqual(code, 0, err)
        self.assertIs(self.sent[0]["input"]["generate_audio"], True)
        self.assertEqual(self.cost_arg("--audio-enabled"), "true")

    def test_no_audio_refused_where_the_model_has_no_switch(self):
        for model in ("google/veo-3.1-lite", "veo-3.1-generate-preview"):
            code, _, err = self.run_main("--model", model, "--no-audio")
            self.assertNotEqual(code, 0, model)
            self.assertEqual(self.sent, [])

    # gap 1
    def test_multi_prompt_reaches_kling(self):
        shots = json.dumps([{"prompt": "a", "duration": 3}, {"prompt": "b", "duration": 5}])
        code, _, err = self.run_main("--duration", "8", "--multi-prompt", shots)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.sent[0]["input"]["multi_prompt"], shots)

    def test_multi_prompt_refused_when_wrong(self):
        short = json.dumps([{"prompt": "a", "duration": 3}])
        for argv in (["--duration", "8", "--multi-prompt", short],
                     ["--model", "google/veo-3.1-fast", "--multi-prompt", short]):
            code, _, err = self.run_main(*argv)
            self.assertNotEqual(code, 0)
            self.assertEqual(self.sent, [])

    # gap 5
    def test_output_name(self):
        for name in ("S1.1_steam", "S1.2_steam.mp4"):
            code, result, err = self.run_main("--output-name", name)
            self.assertEqual(code, 0, err)
            self.assertEqual(Path(result["path"]).name, name.removesuffix(".mp4") + ".mp4")

    def test_output_name_never_overwrites_or_leaves_the_folder(self):
        (self.dir / "kept.mp4").write_bytes(b"paid for")
        for name in ("kept", "../out", "a/b", "", ".."):
            code, _, err = self.run_main("--output-name", name)
            self.assertNotEqual(code, 0, name)
        self.assertEqual(self.sent, [], "refused before anything is paid for")
        self.assertEqual((self.dir / "kept.mp4").read_bytes(), b"paid for")

    # gap 8 - already guarded, pinned here
    def test_veo_refuses_a_kling_duration_before_any_call(self):
        code, _, err = self.run_main("--model", "google/veo-3.1-fast", "--duration", "5")
        self.assertNotEqual(code, 0)
        self.assertIn("[4, 6, 8]", err)
        self.assertEqual(self.sent, [])


if __name__ == "__main__":
    unittest.main()
