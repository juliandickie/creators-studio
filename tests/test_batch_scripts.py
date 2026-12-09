"""The four image batch scripts share generate.post_gemini (no network).

Each test runs a three-image batch against a fake Google: image 1 gets a 503
and then an image, image 2 gets a 400, image 3 gets an image. The 503 must be
retried, the 400 must not stop the batch, and every request must carry the key
in the x-goog-api-key header with the 600 s timeout.
"""
import base64
import contextlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "create-image" / "scripts"))

PNG = b"\x89PNG\r\n\x1a\nfake"


def ok():
    resp = mock.MagicMock()
    reply = {"candidates": [{"content": {"parts": [{"inlineData": {"data": base64.b64encode(PNG).decode()}}]}}]}
    resp.__enter__.return_value.read.return_value = json.dumps(reply).encode()
    return resp


def http_error(code):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b'{"error": {"code": %d}}' % code))


class BatchCase(unittest.TestCase):
    def run_batch(self, fn):
        """Run fn against the fake Google; return its stdout and the request bodies."""
        replies = [http_error(503), ok(), http_error(400), ok()]
        with mock.patch.object(urllib.request, "urlopen", side_effect=replies) as urlopen, \
             mock.patch("time.sleep"), mock.patch("sys.stderr", new=io.StringIO()), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            fn()
        self.assertEqual(urlopen.call_count, 4)  # the 503 was retried once, the 400 never
        for call in urlopen.call_args_list:
            req = call.args[0]
            self.assertNotIn("key=", req.full_url)
            self.assertEqual(req.get_header("X-goog-api-key"), "k")
            self.assertEqual(call.kwargs["timeout"], 600)
        return out.getvalue(), [json.loads(c.args[0].data) for c in urlopen.call_args_list]


class TestSlides(BatchCase):
    def test_one_failed_slide_does_not_stop_the_deck(self):
        import slides
        with tempfile.TemporaryDirectory() as d:
            md = Path(d) / "prompts.md"
            md.write_text("".join(f"## Slide 0{i} - Slide {i}\n```\nprompt {i}\n```\n\n" for i in (1, 2, 3)))
            argv = ["slides.py", "generate", "--prompts", str(md), "--output", d, "--resolution", "1K", "--api-key", "k"]
            with mock.patch.object(sys, "argv", argv):
                out, _ = self.run_batch(slides.main)
            summary = json.loads(out.strip().splitlines()[-1])
            self.assertEqual((summary["succeeded"], summary["failed"]), (2, 1))
            self.assertEqual(sorted(p.name for p in Path(d).glob("slide-*")),
                             ["slide-01-slide-1.png", "slide-03-slide-3.png"])


class TestSocial(BatchCase):
    def test_one_failed_shape_does_not_stop_the_rest(self):
        import social
        sized = {"success": True, "method": "resize_only", "tool": "fake", "warning": None,
                 "source_dimensions": (1, 1), "output_dimensions": (1, 1)}
        with tempfile.TemporaryDirectory() as d:
            argv = ["social.py", "generate", "--prompt", "p", "--platforms", "ig-feed,yt-thumb,ig-story",
                    "--output", d, "--api-key", "k"]
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(social, "resize_for_platform", return_value=sized):
                _, bodies = self.run_batch(social.main)
            summary = json.loads((Path(d) / "social-summary.json").read_text())
        self.assertEqual((summary["succeeded"], summary["failed"]), (2, 1))
        configs = [b["generationConfig"]["imageConfig"] for b in bodies]
        # yt-thumb (3840x2160) is over the exact-size budget, so it renders at 4K with its ratio
        self.assertEqual(configs[:2], [{"aspectRatio": "16:9", "imageSize": "4K"}] * 2)
        for config in configs[2:]:  # the others take the exact-shape path: "WxH" and no ratio
            self.assertRegex(config["imageSize"], r"^\d+x\d+$")
            self.assertNotIn("aspectRatio", config)


class TestAbTester(BatchCase):
    def test_one_failed_variation_keeps_its_slot(self):
        import abtester
        with tempfile.TemporaryDirectory() as d:
            argv = ["abtester.py", "generate", "--idea", "a cup", "--resolution", "1K", "--api-key", "k"]
            with mock.patch.object(sys, "argv", argv), \
                 mock.patch.object(abtester, "OUTPUT_DIR", Path(d)), \
                 mock.patch.object(abtester, "HISTORY_DIR", Path(d) / "history"):
                out, _ = self.run_batch(abtester.main)
        variations = json.loads(out)["variations"]
        self.assertEqual([v["style"] for v in variations], ["literal", "creative", "premium"])
        self.assertIn("image_path", variations[0])
        self.assertTrue(variations[1]["error"].startswith("HTTP 400"))
        self.assertEqual(variations[1]["cost"], 0)
        self.assertIn("image_path", variations[2])


class TestBrandbook(BatchCase):
    def test_one_failed_image_does_not_stop_the_book(self):
        # CI has no python-pptx; generate_images never touches it.
        fake_pptx = {name: mock.MagicMock() for name in
                     ("pptx", "pptx.util", "pptx.dml", "pptx.dml.color", "pptx.enum", "pptx.enum.text")}
        with mock.patch.dict(sys.modules, fake_pptx), tempfile.TemporaryDirectory() as d:
            import brandbook
            plan = [{"id": f"img-{i}", "prompt": f"p{i}", "description": f"Image {i}",
                     "aspect_ratio": "16:9", "resolution": "1K"} for i in (1, 2, 3)]
            result = []
            self.run_batch(lambda: result.extend(brandbook.generate_images(plan, {}, Path(d), "k")))
            paths, succeeded, failed = result
            self.assertEqual((succeeded, failed), (2, 1))
            self.assertEqual(sorted(paths), ["img-1", "img-3"])


class TestRaiseErrors(unittest.TestCase):
    def test_raise_path_carries_the_status_and_exit_path_is_unchanged(self):
        import generate
        with mock.patch.object(urllib.request, "urlopen", side_effect=[http_error(400)]), \
             self.assertRaises(generate.GeminiError) as caught:
            generate.post_gemini("m", "k", {}, raise_errors=True)
        self.assertEqual(caught.exception.status, 400)
        with mock.patch.object(urllib.request, "urlopen", side_effect=[http_error(400)]), \
             mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
            generate.post_gemini("m", "k", {})
        self.assertEqual(json.loads(out.call_args.args[0])["status"], 400)

    def test_dropped_connection_is_a_failed_image_not_a_crash(self):
        import http.client
        import generate
        with mock.patch.object(urllib.request, "urlopen", side_effect=http.client.RemoteDisconnected("gone")), \
             self.assertRaises(generate.GeminiError) as caught:
            generate.post_gemini("m", "k", {}, raise_errors=True)
        self.assertIsNone(caught.exception.status)
        self.assertTrue(str(caught.exception).startswith("Connection lost"))


if __name__ == "__main__":
    unittest.main()
