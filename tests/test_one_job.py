#!/usr/bin/env python3
"""Simple tests for the one_job agent template."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Import after potential path setup; tests expect to be run from repo root
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.one_job import take_screenshot, MINIMAL_PNG, run_job


class TestOneJob(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cwd = Path.cwd()
        # Run in a temp dir so we don't pollute the real artifacts/
        os_chdir = patch("os.chdir")
        # Simpler: just patch Path behaviors or use a context that changes cwd
        self.addCleanup(self.tmp.cleanup)

    def test_minimal_png_is_valid_header(self):
        self.assertTrue(MINIMAL_PNG.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertIn(b"IHDR", MINIMAL_PNG)
        self.assertIn(b"IEND", MINIMAL_PNG)

    def test_take_screenshot_creates_png_and_txt(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Monkeypatch the artifacts base by changing directory
            import os
            old_cwd = os.getcwd()
            try:
                os.chdir(tmpdir)
                path = take_screenshot("test_shot")
                self.assertTrue(path.exists())
                self.assertTrue(path.name.endswith(".png"))
                self.assertEqual(path.read_bytes()[:8], MINIMAL_PNG[:8])
                txt = path.with_suffix(".txt")
                self.assertTrue(txt.exists())
                content = txt.read_text()
                self.assertIn("test_shot", content)
                self.assertIn("placeholder", content.lower())
            finally:
                os.chdir(old_cwd)

    def test_run_job_returns_success_dict(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            import os
            old_cwd = os.getcwd()
            try:
                os.chdir(tmpdir)
                result = run_job("unit test task")
                self.assertEqual(result["status"], "success")
                self.assertIn("duration_seconds", result)
                self.assertGreaterEqual(result["duration_seconds"], 0)
                self.assertIn("log", result)
                self.assertTrue(Path(result["log"]).exists())
                self.assertIn("screenshots", result)
                self.assertGreaterEqual(len(result["screenshots"]), 1)
            finally:
                os.chdir(old_cwd)


if __name__ == "__main__":
    unittest.main()
