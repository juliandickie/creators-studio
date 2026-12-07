"""Tests for skills/create-image/scripts/replicate_generate.py output parsing."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "skills" / "create-image" / "scripts"),
)

import replicate_generate


class TestOutputParsing(unittest.TestCase):
    def _run(self, output):
        argv = ["replicate_generate.py", "--prompt", "x", "--api-key", "r8_test"]
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(replicate_generate, "create_prediction", return_value={"output": output}), \
             mock.patch.object(replicate_generate, "download_image", return_value="/tmp/x.png") as dl, \
             mock.patch("builtins.print"):
            replicate_generate.main()
        return dl.call_args.args[0]

    def test_list_output_from_nano_banana_2_1(self):
        # google/nano-banana-2.1 returned a one-item list on 2026-12-07.
        self.assertEqual(self._run(["https://replicate.delivery/a.png"]), "https://replicate.delivery/a.png")

    def test_string_output_still_works(self):
        self.assertEqual(self._run("https://replicate.delivery/b.png"), "https://replicate.delivery/b.png")


if __name__ == "__main__":
    unittest.main()
