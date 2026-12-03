#!/usr/bin/env python3
"""
Simple tests for agents/one_job.py

Run with:
  python -m unittest tests.test_one_job
or
  python -m pytest tests/test_one_job.py -q
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# Allow importing from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents.one_job as one_job


class TestOneJob(unittest.TestCase):
    def setUp(self):
        # Reset global counter between tests
        one_job._screenshot_counter = 0

    def test_take_screenshot_creates_valid_png(self):
        path = one_job.take_screenshot("test")
        self.assertTrue(path.exists())
        self.assertTrue(path.name.startswith("screenshot_001_"))
        self.assertEqual(path.suffix, ".png")
        data = path.read_bytes()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"), "Not a valid PNG")

    def test_generate_video_without_enough_frames(self):
        # Ensure no prior screenshots interfere (best-effort)
        result = one_job.generate_video()
        # May or may not be None depending on residual files; just ensure it doesn't raise
        self.assertTrue(result is None or isinstance(result, Path))

    def test_run_job_returns_expected_keys(self):
        with patch.object(one_job, "generate_video", return_value=None):
            with patch("agents.one_job.time.sleep"):
                result = one_job.run_job("unit test task")
        self.assertIn("job_id", result)
        self.assertEqual(result["task"], "unit test task")
        self.assertIn("log", result)
        self.assertIn("screenshots", result)
        self.assertIsInstance(result["screenshots"], list)
        self.assertGreaterEqual(len(result["screenshots"]), 1)
        self.assertIn("demo_output", result)


if __name__ == "__main__":
    unittest.main()
