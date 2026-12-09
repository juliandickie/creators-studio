"""Tests for v4.2.1 pricing modes in cost_tracker.py."""
import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "skills" / "create-image" / "scripts"),
)

import cost_tracker


class TestCostTrackerPerSecondByResolution(unittest.TestCase):
    def test_veo_lite_720p_8s(self):
        # 720p: $0.05/s × 8s = $0.40
        cost = cost_tracker._lookup_cost(
            "veo-3.1-lite", "720p", duration_s=8,
        )
        self.assertEqual(cost, 0.40)

    def test_veo_lite_1080p_8s(self):
        # 1080p: $0.08/s × 8s = $0.64
        cost = cost_tracker._lookup_cost(
            "veo-3.1-lite", "1080p", duration_s=8,
        )
        self.assertEqual(cost, 0.64)

    def test_unknown_resolution_returns_none(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-lite", "4K", duration_s=8,
        )
        self.assertIsNone(cost)

    def test_missing_duration_returns_none(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-lite", "720p",
        )
        self.assertIsNone(cost)

    def test_negative_duration_returns_none(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-lite", "720p", duration_s=-5,
        )
        self.assertIsNone(cost)

    def test_batch_discount_applies(self):
        # $0.05/s × 8s × BATCH_DISCOUNT (check the multiplier matches the constant)
        cost = cost_tracker._lookup_cost(
            "veo-3.1-lite", "720p", duration_s=8, batch=True,
        )
        expected = round(0.05 * 8 * cost_tracker.BATCH_DISCOUNT, 4)
        self.assertEqual(cost, expected)


class TestCostTrackerPerSecondByAudio(unittest.TestCase):
    def test_veo_fast_with_audio_8s(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-fast", "1080p",
            duration_s=8, audio_enabled=True,
        )
        self.assertEqual(cost, 1.20)  # $0.15 × 8

    def test_veo_fast_without_audio_8s(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-fast", "1080p",
            duration_s=8, audio_enabled=False,
        )
        self.assertEqual(cost, 0.80)  # $0.10 × 8

    def test_veo_standard_with_audio_8s(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1", "1080p",
            duration_s=8, audio_enabled=True,
        )
        self.assertEqual(cost, 3.20)  # $0.40 × 8

    def test_missing_audio_flag_returns_none(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-fast", "1080p", duration_s=8,
        )
        self.assertIsNone(cost)

    def test_negative_duration_returns_none(self):
        cost = cost_tracker._lookup_cost(
            "veo-3.1-fast", "1080p", duration_s=-5, audio_enabled=True,
        )
        self.assertIsNone(cost)


class TestCostTrackerPerSecondByResolutionAndAudio(unittest.TestCase):
    def test_kling_v3_pro_audio_8s(self):
        # 1080p with audio: $0.336/s × 8s = $2.688
        cost = cost_tracker._lookup_cost(
            "kling-v3", "1080p",
            duration_s=8, audio_enabled=True,
        )
        self.assertEqual(cost, 2.688)

    def test_kling_v3_standard_no_audio_8s(self):
        # 720p without audio: $0.168/s × 8s = $1.344
        cost = cost_tracker._lookup_cost(
            "kling-v3", "720p",
            duration_s=8, audio_enabled=False,
        )
        self.assertEqual(cost, 1.344)

    def test_kling_v3_omni_cheaper_than_v3_on_audio(self):
        # Omni pro-audio: $0.28 × 8 = $2.24 (cheaper than v3's $2.688)
        cost = cost_tracker._lookup_cost(
            "kling-v3-omni", "1080p",
            duration_s=8, audio_enabled=True,
        )
        self.assertEqual(cost, 2.24)

    def test_missing_fields_returns_none(self):
        # All of resolution, audio_enabled, duration_s required
        cost = cost_tracker._lookup_cost(
            "kling-v3", "1080p", duration_s=8,
        )
        self.assertIsNone(cost)

    def test_negative_duration_returns_none(self):
        cost = cost_tracker._lookup_cost(
            "kling-v3", "1080p", duration_s=-5, audio_enabled=True,
        )
        self.assertIsNone(cost)

    def test_kling_v3_720p_pro_audio_8s(self):
        # 720p with audio: $0.252/s × 8s = $2.016
        cost = cost_tracker._lookup_cost(
            "kling-v3", "720p", duration_s=8, audio_enabled=True,
        )
        self.assertEqual(cost, 2.016)


class TestCostLoggingSmoke(unittest.TestCase):
    """Smoke test for the CLI surface used by video_generate.py callers."""

    def test_cli_log_accepts_new_flags(self):
        """Minimal check that the log subcommand accepts the v4.2.1 flags
        without errors. Doesn't verify ledger write - just CLI surface."""
        import subprocess
        import tempfile
        # Point HOME to a temp dir so we don't pollute real ~/.banana
        with tempfile.TemporaryDirectory() as tmpdir:
            env = {"HOME": tmpdir, "PATH": "/usr/bin:/bin"}
            result = subprocess.run(
                [
                    "python3",
                    str(Path(__file__).resolve().parent.parent
                        / "skills" / "create-image" / "scripts" / "cost_tracker.py"),
                    "log",
                    "--model", "kling-v3",
                    "--resolution", "1080p",
                    "--duration-s", "8",
                    "--audio-enabled", "true",
                    "--prompt", "smoke test",
                ],
                capture_output=True,
                timeout=10,
                env=env,
            )
            # We tolerate non-zero returncodes (e.g., if ledger fs fails)
            # but the process must NOT crash with "unrecognized arguments".
            self.assertNotIn(b"unrecognized arguments", result.stderr)
            self.assertNotIn(b"error: argument", result.stderr)


class TestSubscriptionBilling(unittest.TestCase):
    """v4.3.0: ElevenLabs Scribe v2 is subscription-billed - logs 0.0 marginal
    cost rather than a fabricated per-minute rate, and never triggers the
    unknown-model image-pricing fallback."""

    # scribe-v3 is the default since v4.10.0, so its row must exist too.
    def test_scribe_costs_zero(self):
        for model in ("scribe-v3", "scribe-v2"):
            self.assertEqual(cost_tracker._lookup_cost(model, "50s"), 0.0)

    def test_scribe_models_are_known(self):
        # Known key → no partial-match / unknown-model fallback path.
        for model in ("scribe-v3", "scribe-v2"):
            self.assertIn(model, cost_tracker.PRICING)
            self.assertTrue(cost_tracker.PRICING[model].get("subscription"))


if __name__ == "__main__":
    unittest.main()


class TestImagePricing(unittest.TestCase):
    """v4.11.0: per-image prices from Google's model pages (2026-12-07)."""

    def test_nano_banana_2_1_at_2k(self):
        self.assertEqual(cost_tracker._lookup_cost("gemini-nano-banana-2.1", "2K"), 0.0504)

    def test_shut_down_preview_id_prices_as_nano_banana_2(self):
        # The MCP server still runs the preview id; its partial match must hit
        # gemini-3.1-flash-image, not the cheaper 2.1 row.
        self.assertEqual(cost_tracker._lookup_cost("gemini-3.1-flash-image-preview", "1K"), 0.067)


class TestNanoBanana3AndSeedreamPricing(unittest.TestCase):
    """v4.12.0: prices read off Google's and Replicate's pages on 2026-12-09."""

    def test_nano_banana_3_tiers_and_exact_sizes(self):
        look = cost_tracker._lookup_cost
        self.assertEqual(look("gemini-nano-banana-3", "8K"), 0.3402)
        self.assertEqual(look("gemini-nano-banana-3", "1152x864"), 0.0336)   # 1K tier
        self.assertEqual(look("gemini-nano-banana-3", "1080x1350"), 0.0504)  # billed as 2K live
        self.assertEqual(look("gemini-nano-banana-3", "10880x6120"), 0.3402)  # 16:9 at 8K

    def test_seedream_slugs_are_known_and_priced(self):
        self.assertEqual(cost_tracker._lookup_cost("bytedance/seedream-5-lite", "3K"), 0.035)
        self.assertEqual(cost_tracker._lookup_cost("bytedance/seedream-5-pro", "2K"), 0.09)

    def test_log_count_bills_every_returned_image(self):
        import io
        import json
        import tempfile
        from contextlib import redirect_stdout
        from types import SimpleNamespace
        import unittest.mock
        with tempfile.TemporaryDirectory() as d:
            ledger = Path(d) / "costs.json"
            with unittest.mock.patch.object(cost_tracker, "LEDGER_PATH", ledger), \
                 redirect_stdout(io.StringIO()) as out:
                cost_tracker.cmd_log(SimpleNamespace(model="bytedance/seedream-5-lite", resolution="2K",
                                                     prompt="set", count=4, batch=False))
            self.assertEqual(json.loads(out.getvalue())["cost"], 0.14)
            self.assertEqual(json.loads(ledger.read_text())["total_images"], 4)
