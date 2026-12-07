"""v4.11.0: saved images are named by their real format, not always .png."""
import os
import sys
import tempfile
import time
import unittest
import unittest.mock
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "create-image" / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "create-video" / "scripts"))

from generate import image_ext  # noqa: E402
import video_sequence  # noqa: E402


class TestImageExt(unittest.TestCase):
    def test_jpeg_png_webp(self):
        self.assertEqual(image_ext(b"\xff\xd8\xff\xe0rest"), ".jpg")
        self.assertEqual(image_ext(b"\x89PNG\r\n\x1a\n"), ".png")
        self.assertEqual(image_ext(b"RIFF\x00\x00\x00\x00WEBPVP8 "), ".webp")


class TestStoryboardFrameFile(unittest.TestCase):
    def test_finds_jpg_and_prefers_newest(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(video_sequence._frame_file(d, "start", 1).name, "start-01.png")
            old = Path(d) / "start-01.png"
            old.write_bytes(b"old")
            new = Path(d) / "start-01.jpg"
            new.write_bytes(b"new")
            os.utime(old, (time.time() - 60, time.time() - 60))
            self.assertEqual(video_sequence._frame_file(d, "start", 1), new)


if __name__ == "__main__":
    unittest.main()


class TestSocialCopyFallback(unittest.TestCase):
    def test_copy_keeps_source_extension(self):
        import social
        with tempfile.TemporaryDirectory() as d, \
             unittest.mock.patch.object(social.shutil, "which", return_value=None), \
             unittest.mock.patch.object(social, "inspect_dimensions", return_value=(1024, 1024)):
            src = Path(d) / "original.jpg"
            src.write_bytes(b"\xff\xd8\xff\xe0jpeg")
            result = social.resize_for_platform(src, Path(d) / "ig-feed_1080x1350.png", 1080, 1350)
            self.assertEqual(result["method"], "copy_fallback")
            self.assertTrue(result["output_path"].endswith("ig-feed_1080x1350.jpg"))
            self.assertTrue(Path(result["output_path"]).exists())


class TestGenerateHistory(unittest.TestCase):
    """v4.11.0: multi-turn history is sent back with the model's thoughtSignature intact."""

    def test_second_turn_sends_first_turn_verbatim(self):
        import base64
        import io
        import json
        import generate
        jpeg = base64.b64encode(b"\xff\xd8\xff\xe0fake").decode()
        reply = {"candidates": [{"content": {"role": "model", "parts": [
            {"inlineData": {"mimeType": "image/jpeg", "data": jpeg}, "thoughtSignature": "sig-1"}]}}]}
        sent = []

        def fake_urlopen(req, timeout=None):
            sent.append(json.loads(req.data))
            resp = mock.MagicMock()
            resp.__enter__.return_value.read.return_value = json.dumps(reply).encode()
            return resp

        history = []
        with tempfile.TemporaryDirectory() as d, \
             mock.patch.object(generate, "OUTPUT_DIR", Path(d)), \
             mock.patch.object(generate.urllib.request, "urlopen", side_effect=fake_urlopen):
            first = generate.generate_image("a fox", "m", "1:1", "1K", "k", history=history)
            generate.generate_image("now sitting", "m", "1:1", "1K", "k", history=history)
        self.assertTrue(first["path"].endswith(".jpg"))
        second_contents = sent[1]["contents"]
        self.assertEqual([c["role"] for c in second_contents], ["user", "model", "user"])
        self.assertEqual(second_contents[1]["parts"][0]["thoughtSignature"], "sig-1")
        self.assertEqual(second_contents[0]["parts"], [{"text": "a fox"}])  # the user's words, not the reply
        self.assertEqual(len(history), 4)
