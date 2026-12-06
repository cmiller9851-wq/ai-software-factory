#!/usr/bin/env python3
"""Simple unit tests for agents/one_job.py helpers."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Import after potential path setup
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.one_job import take_screenshot, generate_video, MINIMAL_PNG


class TestOneJob(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cwd = Path.cwd()
        os_chdir = Path(self.tmp.name)
        # Ensure artifacts dirs exist under temp
        (os_chdir / "artifacts" / "screenshots").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "videos").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "logs").mkdir(parents=True, exist_ok=True)
        # Change to temp dir for the test
        import os
        os.chdir(self.tmp.name)

    def tearDown(self):
        import os
        os.chdir(self.orig_cwd)
        self.tmp.cleanup()

    def test_take_screenshot_creates_valid_png(self):
        path = take_screenshot("test_shot")
        self.assertTrue(path.exists())
        self.assertEqual(path.suffix, ".png")
        data = path.read_bytes()
        self.assertEqual(data, MINIMAL_PNG)
        # Metadata sidecar should exist
        meta = path.with_suffix(".txt")
        self.assertTrue(meta.exists())
        content = meta.read_text()
        self.assertIn("test_shot", content)

    def test_generate_video_no_ffmpeg(self):
        # Create two dummy screenshots
        d = Path("artifacts/screenshots")
        (d / "a.png").write_bytes(MINIMAL_PNG)
        (d / "b.png").write_bytes(MINIMAL_PNG)
        with patch("subprocess.run", side_effect=FileNotFoundError("ffmpeg")):
            result = generate_video()
            self.assertIsNone(result)

    def test_generate_video_insufficient_screenshots(self):
        result = generate_video()
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
