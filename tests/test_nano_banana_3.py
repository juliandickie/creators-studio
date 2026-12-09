"""v4.12.0: Nano Banana 3 request fields and multi-image replies (no network)."""
import base64
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "create-image" / "scripts"))

import edit  # noqa: E402
import generate  # noqa: E402

JPEG = b"\xff\xd8\xff\xe0fake"
PNG = b"\x89PNG\r\n\x1a\nfake"
SVG = b'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg"/>'


def b64(data):
    return base64.b64encode(data).decode()


def reply(*parts):
    return {"candidates": [{"content": {"role": "model", "parts": list(parts)}}]}


class Call:
    """Run generate_image against a fake post_gemini; keep the body and the result."""

    def __init__(self, response, **kwargs):
        self.body = None
        with tempfile.TemporaryDirectory() as d, \
             mock.patch.object(generate, "OUTPUT_DIR", Path(d)), \
             mock.patch.object(generate, "post_gemini", side_effect=self._post(response)):
            self.result = generate.generate_image(**{"prompt": "p", "model": "m", "aspect_ratio": None,
                                                     "resolution": None, "api_key": "k", **kwargs})
            self.files = {Path(p).suffix: Path(p).read_bytes() for p in self.result.get("paths", [self.result["path"]])}

    def _post(self, response):
        def post(model, api_key, body):
            self.body = body
            return response
        return post


class TestRequestBody(unittest.TestCase):
    def test_new_fields_land_where_google_expects_them(self):
        c = Call(reply({"inlineData": {"data": b64(PNG)}}), aspect_ratio="1:1", resolution="8K",
                 background="transparent", output_format="png", thinking_level="medium")
        cfg = c.body["generationConfig"]
        self.assertEqual(cfg["imageConfig"], {"aspectRatio": "1:1", "imageSize": "8K", "background": "TRANSPARENT"})
        self.assertEqual(cfg["responseFormat"], {"image": {"mimeType": "IMAGE_PNG"}})
        self.assertEqual(cfg["thinkingConfig"], {"thinkingLevel": "medium"})

    def test_unset_size_and_ratio_are_left_to_the_model(self):
        c = Call(reply({"inlineData": {"data": b64(JPEG)}}))
        self.assertNotIn("imageConfig", c.body["generationConfig"])

    def test_upscale_sends_images_only(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.jpg"
            src.write_bytes(JPEG)
            c = Call(reply({"inlineData": {"data": b64(JPEG)}}), prompt=None, task="upscale",
                     resolution="4K", reference_images=[str(src)])
        parts = c.body["contents"][-1]["parts"]
        self.assertEqual([list(p) for p in parts], [["inlineData"]])
        self.assertEqual(c.body["generationConfig"]["imageConfig"], {"imageSize": "4K", "task": "UPSCALE"})
        self.assertEqual(c.body["generationConfig"]["responseModalities"], ["IMAGE"])

    def test_mask_tags_base_image_and_mask(self):
        with tempfile.TemporaryDirectory() as d:
            src, mask = Path(d) / "in.jpg", Path(d) / "mask.png"
            src.write_bytes(JPEG)
            mask.write_bytes(PNG)
            c = Call(reply({"inlineData": {"data": b64(JPEG)}}), reference_images=[str(src)], mask=str(mask))
        tags = [p.get("imageMetadata", {}).get("referenceType") for p in c.body["contents"][-1]["parts"]]
        self.assertEqual(tags, [None, "BASE_IMAGE", "MASK"])

    def test_mask_without_image_is_refused_before_any_call(self):
        with mock.patch.object(generate, "post_gemini") as post, mock.patch("sys.stdout"), \
             self.assertRaises(SystemExit):
            generate.generate_image("p", "m", None, None, "k", mask="m.png")
        post.assert_not_called()


class TestMultiImageReply(unittest.TestCase):
    def test_svg_and_preview_are_both_saved_and_thoughts_skipped(self):
        c = Call(reply({"toolCall": {"toolType": "MEDIA_PROCESSING"}},
                       {"inlineData": {"data": b64(JPEG)}, "thought": True},
                       {"inlineData": {"data": b64(SVG)}},
                       {"inlineData": {"data": b64(PNG)}},
                       {"text": "done"}), task="svg")
        self.assertEqual(Path(c.result["path"]).suffix, ".svg")
        self.assertEqual(sorted(c.files), [".png", ".svg"])
        self.assertEqual(c.files[".svg"], SVG)
        self.assertEqual(c.result["text"], "done")

    def test_single_image_keeps_the_old_result_shape(self):
        c = Call(reply({"inlineData": {"data": b64(JPEG)}}))
        self.assertNotIn("paths", c.result)
        self.assertTrue(c.result["path"].endswith(".jpg"))


class TestSlowJobs(unittest.TestCase):
    def test_slow_reply_waits_long_enough_and_fails_cleanly(self):
        """Google bills 8K and layer jobs the client gives up on, and asks for >= 300 s."""
        with mock.patch.object(generate.urllib.request, "urlopen", side_effect=TimeoutError) as urlopen, \
             mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
            generate.post_gemini("m", "k", {})
        self.assertGreaterEqual(urlopen.call_args.kwargs["timeout"], 300)
        self.assertIn('"error": true', out.call_args.args[0])


class TestLayerSize(unittest.TestCase):
    """Layers ask for the source's exact pixel size so they line up with it."""

    def test_png_and_jpeg_sizes(self):
        import struct
        png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 1152, 864) + b"\x08\x06\0\0\0"
        app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\0" + b"\0" * 9
        sof0 = b"\xff\xc0" + struct.pack(">HBHH", 17, 8, 1350, 1080) + b"\0" * 10
        jpeg = b"\xff\xd8" + app0 + b"\xff" + sof0  # one fill byte before the marker
        self.assertEqual(generate.image_size(png), (1152, 864))
        self.assertEqual(generate.image_size(jpeg), (1080, 1350))
        self.assertIsNone(generate.image_size(b"RIFF\0\0\0\0WEBPVP8 "))
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.jpg"
            src.write_bytes(jpeg)
            self.assertEqual(edit.layer_size(src), "1080x1350")
            self.assertEqual(edit.layer_size(src, "2K"), "2K")
            big = Path(d) / "big.png"  # 24 MP; the old area rule asked for 2508x1672, which Google refuses
            big.write_bytes(png[:16] + struct.pack(">II", 6000, 4000) + png[24:])
            w, h = map(int, edit.layer_size(big).split("x"))
            self.assertLessEqual(generate.patches(w, h), generate.PATCH_BUDGET)
            self.assertAlmostEqual(w / h, 1.5, places=2)
            wide = Path(d) / "wide.png"  # past 8:1: keep the shape so the check refuses it, never clamp
            wide.write_bytes(png[:16] + struct.pack(">II", 9000, 1000) + png[24:])
            self.assertEqual(edit.layer_size(wide), "9000x1000")


class TestSizes(unittest.TestCase):
    def test_valid_resolution(self):
        for ok in ("1K", "8K", "1080x1350", "5900x1000"):
            self.assertTrue(generate.valid_resolution(ok), ok)
        for bad in ("8k", "0x100", "1080X1350", "1080x", "16K"):
            self.assertFalse(generate.valid_resolution(bad), bad)

    def test_generate_refuses_a_size_google_would_refuse_before_the_call(self):
        # Google answers both with a free 400 that blames the aspect ratio.
        for size, says in (("3840x2160", "over the 2K budget"), ("5695x704", "1:8 to 8:1")):
            with mock.patch.object(generate, "post_gemini") as post, \
                 mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
                generate.generate_image("p", "m", None, size, "k")
            post.assert_not_called()
            self.assertIn(says, out.call_args.args[0], size)
        self.assertIn("4K or 8K with --aspect-ratio", generate.exact_size_error("3840x2160"))
        for ok in ("2048x2048", "5696x712", "1080x1350", "4K", None):
            self.assertIsNone(generate.exact_size_error(ok), ok)

    def test_edit_refuses_an_over_budget_size_before_reading_or_sending_anything(self):
        argv = ["edit.py", "--image", "missing.jpg", "--prompt", "brighter", "--resolution", "3840x2160"]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(edit, "resolve_api_key", return_value="k"), \
             mock.patch.object(generate, "post_gemini") as post, \
             mock.patch("builtins.print") as out, self.assertRaises(SystemExit):
            edit.main()
        post.assert_not_called()
        self.assertIn("over the 2K budget", out.call_args.args[0])


class TestEditPrompts(unittest.TestCase):
    def test_layers_prompt_names_every_layer_in_order(self):
        p = edit.layers_prompt(["the cup", "the spoon"])
        self.assertIn("into 3 separate full-canvas registered layers", p)
        self.assertLess(p.index("(2) the cup"), p.index("(3) the spoon"))
        self.assertIn("do not re-center, enlarge, or crop", p)

    def test_cutout_prompt_single_and_many(self):
        self.assertIn("Cut out only the cup", edit.cutout_prompt(["the cup"]))
        self.assertIn("as 2 separate images", edit.cutout_prompt(["a", "b"]))

    def _cli(self, *argv):
        with mock.patch.object(sys, "argv", ["edit.py", *argv]), \
             mock.patch.object(edit, "resolve_api_key", return_value="k"), \
             mock.patch.object(edit, "layer_size", return_value="1152x864"), \
             mock.patch.object(edit, "edit_image", return_value={}) as run, mock.patch("builtins.print"):
            edit.main()
        return run.call_args.kwargs

    def test_cli_cutout_defaults_to_transparent_and_layers_to_png(self):
        self.assertEqual(self._cli("--image", "a.jpg", "--cutout", "the cup")["background"], "transparent")
        kw = self._cli("--image", "a.jpg", "--layers", "the cup")
        self.assertEqual((kw["output_format"], kw["background"], kw["resolution"]), ("png", None, "1152x864"))

    def test_cli_upscale_refuses_a_prompt(self):
        with mock.patch("sys.stderr"), self.assertRaises(SystemExit):
            self._cli("--image", "a.jpg", "--task", "upscale", "--prompt", "sharper")
        self.assertIsNone(self._cli("--image", "a.jpg", "--task", "upscale")["prompt"])


if __name__ == "__main__":
    unittest.main()


class TestSocialExactShapes(unittest.TestCase):
    """v4.12.0: social placements render at their true shape, at the largest exact size Google accepts."""

    def test_same_shapes_share_a_call(self):
        import social
        groups = social.group_by_shape(["ig-feed", "fb-portrait", "li-banner", "x-header", "ig-square"])
        self.assertIn(["ig-feed", "fb-portrait"], [sorted(g, reverse=True) for g in groups])

    def test_patch_rule_matches_the_live_probes(self):
        # Probed on gemini-nano-banana-3, 2026-12-09. An area rule (<= 2048*2048) passes
        # 1831x2289 and 2047x2049, and rounding to the nearest patch passes 2047x2049.
        import social
        passed = {"1448x1810", "2560x1000", "2048x2048", "1080x1350"}
        failed = {"1832x2288", "1831x2289", "3547x1182", "3840x2160", "2047x2049", "1600x2624"}
        for size in passed | failed:
            w, h = map(int, size.split("x"))
            self.assertEqual(generate.patches(w, h) <= generate.PATCH_BUDGET, size in passed, size)

    def test_every_placement_gets_the_largest_accepted_size_of_its_shape(self):
        import social
        for key, spec in social.PLATFORMS.items():
            w, h = spec["pixels"]
            size = social.generation_size(w, h)
            if size is None:  # over the budget: the 4K ratio path renders it
                self.assertGreater(generate.patches(w, h), generate.PATCH_BUDGET, key)
                continue
            gw, gh = map(int, size.split("x"))
            self.assertLessEqual(generate.patches(gw, gh), generate.PATCH_BUDGET, key)       # Google accepts it
            self.assertTrue(gw >= w and gh >= h, key)                                    # always a downscale
            self.assertTrue(1 / 8 <= gw / gh <= 8, key)                                  # Google's shape range
            ratio = min(max(w, h) / min(w, h), 8)                                        # past 8:1 the resize trims
            short, long_ = sorted((gw, gh))
            self.assertLessEqual(abs(long_ - short * ratio), 1, key)                     # about a pixel of shape error
            self.assertGreater(generate.patches(round((short + 1) * ratio), short + 1), generate.PATCH_BUDGET, key)  # largest
