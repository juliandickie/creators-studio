"""Tests for skills/create-image/scripts/replicate_generate.py (no network)."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "skills" / "create-image" / "scripts"),
)

import replicate_generate as rg  # noqa: E402


class TestBuildInputs(unittest.TestCase):
    """v4.12.0: each model gets its own input names, checked before any paid call."""

    def test_nano_banana_3_transparent_8k(self):
        inputs = rg.build_inputs("google/nano-banana-3", "p", resolution="8K", transparent=True,
                                 thinking="minimal", output_format="jpg")
        self.assertEqual((inputs["resolution"], inputs["transparent_background"], inputs["thinking_level"],
                          inputs["output_format"]), ("8K", True, "minimal", "jpg"))

    def test_seedream_lite_set_uses_size_and_sequential_mode(self):
        inputs = rg.build_inputs("bytedance/seedream-5-lite", "p", resolution="3K", max_images=4,
                                 output_format="jpg")
        self.assertEqual((inputs["size"], inputs["sequential_image_generation"], inputs["max_images"],
                          inputs["output_format"]), ("3K", "auto", 4, "jpeg"))
        self.assertNotIn("resolution", inputs)

    def test_wrong_value_or_flag_fails_before_any_call(self):
        for model, kwargs in [("bytedance/seedream-5-pro", {"resolution": "4K"}),
                              ("bytedance/seedream-5-pro", {"transparent": True}),
                              ("google/nano-banana-3", {"google_search": True}),
                              ("google/nano-banana-3", {"aspect_ratio": "8:1"}),
                              ("nope/model", {})]:
            with mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
                rg.build_inputs(model, "p", **kwargs)
            self.assertIn('"error": true', out.call_args.args[0], (model, kwargs))


class TestOutputs(unittest.TestCase):
    def _download(self, output, payloads):
        responses = iter(payloads)

        def fake_urlopen(req, timeout=None):
            resp = mock.MagicMock()
            resp.__enter__.return_value.read.return_value = next(responses)
            return resp

        with tempfile.TemporaryDirectory() as d, mock.patch.object(rg, "OUTPUT_DIR", Path(d)), \
             mock.patch.object(rg.urllib.request, "urlopen", side_effect=fake_urlopen):
            return [Path(p).name for p in rg.download_images(output)]

    def test_string_list_and_set_outputs_are_all_saved_by_real_format(self):
        jpeg, png = b"\xff\xd8\xff\xe0x", b"\x89PNG\r\n\x1a\nx"
        self.assertTrue(self._download("https://r/a.png", [jpeg])[0].endswith(".jpg"))
        names = self._download(["https://r/a", "https://r/b"], [png, jpeg])
        self.assertEqual([n[-6:] for n in names], ["_0.png", "_1.jpg"])

    def test_failed_download_reports_the_paid_urls(self):
        with mock.patch.object(rg.urllib.request, "urlopen", side_effect=rg.urllib.error.URLError("down")), \
             mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
            rg.download_images(["https://r/a", "https://r/b"])
        self.assertIn("https://r/b", out.call_args.args[0])

    def test_poll_rides_out_a_server_error(self):
        blip = rg.urllib.error.HTTPError("u", 502, "Bad Gateway", {}, None)
        self.addCleanup(blip.close)
        done = {"status": "succeeded", "output": "https://r/a"}
        with mock.patch.object(rg, "_api_request", side_effect=[{"urls": {"get": "u"}}, blip, TimeoutError(), done]), \
             mock.patch.object(rg.time, "sleep"):
            self.assertEqual(rg.create_prediction("google/nano-banana-3", {}, "k"), done)

    def test_poll_stops_on_aborted(self):
        with mock.patch.object(rg, "_api_request", side_effect=[{"urls": {"get": "u"}}, {"status": "aborted"}]), \
             mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
            rg.create_prediction("google/nano-banana-3", {}, "k")
        self.assertIn("aborted", out.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
