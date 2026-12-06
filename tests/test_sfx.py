"""Tests for audio_pipeline.generate_sfx (ElevenLabs /v1/sound-generation)
and the config.json model-id overrides for sound effects and music.

Network is mocked via urllib.request.urlopen, so the suite runs offline.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "skills" / "create-video" / "scripts"),
)

import audio_pipeline  # noqa: E402


def _fake_urlopen(body=b"ID3fake-mp3"):
    m = MagicMock()
    m.read.return_value = body
    m.__enter__.return_value = m
    m.__exit__.return_value = False
    return m


class TestGenerateSfx(unittest.TestCase):
    def setUp(self):
        # Ignore the developer's real ~/.creators-studio/config.json.
        p = patch.object(audio_pipeline, "_load_config", return_value={})
        p.start()
        self.addCleanup(p.stop)

    def test_request_shape_and_file_written(self):
        with tempfile.TemporaryDirectory() as d, \
                patch("urllib.request.urlopen", return_value=_fake_urlopen()) as op:
            out = Path(d) / "whoosh.mp3"
            r = audio_pipeline.generate_sfx("a fast whoosh", "k", duration_s=2.5,
                                            loop=True, output_path=out)
            req = op.call_args[0][0]
            self.assertTrue(req.full_url.endswith("/v1/sound-generation"))
            self.assertEqual(req.get_header("Xi-api-key"), "k")
            body = json.loads(req.data)
            self.assertEqual(body["text"], "a fast whoosh")
            self.assertEqual(body["duration_seconds"], 2.5)
            self.assertTrue(body["loop"])
            self.assertEqual(body["model_id"], "eleven_text_to_sound_v3")
            self.assertEqual(out.read_bytes(), b"ID3fake-mp3")
            self.assertEqual(r["path"], str(out))

    def test_duration_omitted_when_none(self):
        with tempfile.TemporaryDirectory() as d, \
                patch("urllib.request.urlopen", return_value=_fake_urlopen()) as op:
            audio_pipeline.generate_sfx("rain", "k", output_path=Path(d) / "r.mp3")
            self.assertNotIn("duration_seconds", json.loads(op.call_args[0][0].data))

    def test_out_of_range_rejected_before_any_call(self):
        with patch("urllib.request.urlopen") as op:
            for kwargs in ({"duration_s": 0.2}, {"duration_s": 31}, {"prompt_influence": 1.5}):
                with self.assertRaises(SystemExit):
                    audio_pipeline.generate_sfx("x", "k", **kwargs)
            op.assert_not_called()


class TestConfiguredModels(unittest.TestCase):
    """config.json keys swap the model id without a code release."""

    def _sent_model(self, call, config):
        with tempfile.TemporaryDirectory() as d, \
                patch.object(audio_pipeline, "_load_config", return_value=config), \
                patch("urllib.request.urlopen", return_value=_fake_urlopen()) as op:
            r = call(Path(d) / "out.mp3")
            sent = json.loads(op.call_args[0][0].data)["model_id"]
            self.assertEqual(r["model_id"], sent)
            return sent

    def test_sfx_default_and_override(self):
        call = lambda out: audio_pipeline.generate_sfx("rain", "k", output_path=out)
        self.assertEqual(self._sent_model(call, {}), "eleven_text_to_sound_v3")
        self.assertEqual(
            self._sent_model(call, {"elevenlabs_sfx_model": "sfx_next"}), "sfx_next")

    def test_music_default_override_and_explicit_arg(self):
        def call(model_id=None):
            return lambda out: audio_pipeline.generate_music_elevenlabs(
                "calm piano", "k", length_ms=5000, model_id=model_id, output_path=out)
        self.assertEqual(self._sent_model(call(), {}), "music_v2_5")
        cfg = {"elevenlabs_music_model": "music_next"}
        self.assertEqual(self._sent_model(call(), cfg), "music_next")
        self.assertEqual(self._sent_model(call("music_v2"), cfg), "music_v2")


if __name__ == "__main__":
    unittest.main()
