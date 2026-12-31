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


def _load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


vg = _load(SCRIPT)
vs = _load(SCRIPT.with_name("video_sequence.py"))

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

    def test_4k_refused_before_any_call(self):
        for model, size in (("google/veo-3.1", "4K"), ("google/veo-3.1-fast", "4k"),
                            ("kwaivgi/kling-v3-video", "4K"), ("pixverse/pixverse-v6", "4K")):
            code, _, err = self.run_main("--model", model, "--resolution", size)
            self.assertNotEqual(code, 0)
            self.assertIn("upscale", err)
        self.assertEqual(self.sent, [])

    def test_small_sizes_are_for_pixverse_only(self):
        code, _, err = self.run_main("--model", "google/veo-3.1", "--resolution", "540p")
        self.assertNotEqual(code, 0)
        self.assertIn("PixVerse only", err)
        self.assertEqual(self.run_main("--model", "pixverse/pixverse-v6", "--resolution", "540p")[0], 0)

    def test_googles_old_ids_go_to_replicate(self):
        with self.assertWarns(DeprecationWarning):
            code, result, err = self.run_main("--model", "veo-3.1-fast-generate-preview")
        self.assertEqual((code, result["model"]), (0, "google/veo-3.1-fast"), err)

    def test_provider_veo_honours_the_tier(self):
        for tier, model in (("lite", "google/veo-3.1-lite"), (None, "google/veo-3.1-fast")):
            with self.assertWarns(DeprecationWarning):
                code, result, err = self.run_main("--provider", "veo", *(["--tier", tier] if tier else []))
            self.assertEqual((code, result["model"]), (0, model), err)

    def test_last_frame_alone_is_refused(self):
        frame = self.dir / "f.png"
        frame.write_bytes(PNG)
        code, _, err = self.run_main("--model", "google/veo-3.1-fast", "--last-frame", str(frame))
        self.assertNotEqual(code, 0)
        self.assertIn("needs --first-frame", err)
        self.assertEqual(self.sent, [])

    def test_kling_says_it_ignores_the_seed(self):
        code, _, err = self.run_main("--seed", "7")
        self.assertEqual(code, 0)
        self.assertIn("seed_ignored", err)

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

    def test_lite_1080p_below_8_seconds_is_720p_and_says_so(self):
        code, result, err = self.run_main("--model", "google/veo-3.1-lite", "--duration", "4")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.sent[0]["input"]["resolution"], "720p")
        self.assertEqual(result["resolution"], "720p")
        self.assertEqual(self.cost_arg("--resolution"), "720p")
        self.assertIn("resolution_downgraded", err)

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
        code, _, err = self.run_main("--model", "google/veo-3.1-lite", "--no-audio")
        self.assertNotEqual(code, 0)
        self.assertIn("always makes audio", err)
        self.assertEqual(self.sent, [])

    # gap 1
    def test_multi_prompt_reaches_kling(self):
        shots = json.dumps([{"prompt": "a", "duration": 3}, {"prompt": "b", "duration": 5}])
        code, _, err = self.run_main("--duration", "8", "--multi-prompt", shots)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.sent[0]["input"]["multi_prompt"], shots)

    def test_multi_prompt_refused_when_wrong(self):
        short = json.dumps([{"prompt": "a", "duration": 3}])
        for argv, reason in ((["--duration", "8", "--multi-prompt", short], "sum to 3"),
                             (["--model", "google/veo-3.1-fast", "--multi-prompt", short], "Kling feature")):
            code, _, err = self.run_main(*argv)
            self.assertNotEqual(code, 0)
            self.assertIn(reason, err)
            self.assertEqual(self.sent, [])

    # gap 5
    def test_output_name(self):
        for name in ("S1.1_steam", "S1.2_steam.mp4"):
            code, result, err = self.run_main("--output-name", name)
            self.assertEqual(code, 0, err)
            self.assertEqual(Path(result["path"]).name, name.removesuffix(".mp4") + ".mp4")

    def test_output_name_never_overwrites_or_leaves_the_folder(self):
        (self.dir / "kept.mp4").write_bytes(b"paid for")
        for name in ("kept", "../out", "a/b", "", "..", "x" * 300):
            code, _, err = self.run_main("--output-name", name)
            self.assertNotEqual(code, 0, name)
            self.assertRegex(err, "already exists|plain file name")
        self.assertEqual(self.sent, [], "refused before anything is paid for")
        self.assertEqual((self.dir / "kept.mp4").read_bytes(), b"paid for")

    def test_a_file_that_appears_while_generating_is_kept(self):
        real = vg._poll_operation

        def slow_poll(**kw):
            (self.dir / "S1.mp4").write_bytes(b"someone else's")
            return real(**kw)

        with mock.patch.object(vg, "_poll_operation", slow_poll):
            code, result, err = self.run_main("--output-name", "S1")
        self.assertEqual(code, 0, err)
        self.assertEqual((self.dir / "S1.mp4").read_bytes(), b"someone else's")
        self.assertEqual(Path(result["path"]).read_bytes(), b"MP4")

    # gap 8 - already guarded, pinned here
    def test_veo_refuses_a_kling_duration_before_any_call(self):
        code, _, err = self.run_main("--model", "google/veo-3.1-fast", "--duration", "5")
        self.assertNotEqual(code, 0)
        self.assertIn("[4, 6, 8]", err)
        self.assertEqual(self.sent, [])

    def test_a_sequence_keeps_every_clip_the_same_size(self):
        lite = "veo-3.1-lite-generate-001"

        def sizes(override, *shots):
            plan = {"shots": [{"duration": d, **({"resolution": r} if r else {})} for d, r in shots]}
            return [vs._shot_resolution(s, plan, override) for s in plan["shots"]]

        self.assertEqual(sizes(lite, (8, None), (4, None)), ["720p", "720p"])
        self.assertEqual(sizes(lite, (8, "1080p"), (4, None)), ["720p", "720p"], "a shot's own 1080p too")
        self.assertEqual(sizes(lite, (8, None), (8, None)), ["1080p", "1080p"])
        self.assertEqual(sizes(None, (8, None), (5, None)), ["1080p", "1080p"], "Kling makes 1080p at any length")

    def test_two_runs_that_finish_together_keep_both_clips(self):
        first, second = (vg._create_output(self.dir, "S1") for _ in range(2))
        with first, second:
            self.assertNotEqual(first.name, second.name)


if __name__ == "__main__":
    unittest.main()
