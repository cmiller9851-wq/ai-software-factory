#!/usr/bin/env python3
"""Simple unit tests for agents/one_job.py helpers."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import json

# Import after potential path setup
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.one_job import take_screenshot, generate_video, MINIMAL_PNG, run_job


class TestOneJob(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cwd = Path.cwd()
        os_chdir = Path(self.tmp.name)
        # Ensure artifacts dirs exist under temp
        (os_chdir / "artifacts" / "screenshots").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "videos").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "logs").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "results").mkdir(parents=True, exist_ok=True)
        # Change to temp dir for the test
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.orig_cwd)
        self.tmp.cleanup()

    def test_take_screenshot_creates_valid_png(self):
        import logging
        logger = logging.getLogger("test")
        path = take_screenshot("test_shot", "testjob123", logger)
        self.assertTrue(path is not None and path.exists())
        self.assertEqual(path.suffix, ".png")
        # Filename must include the job_id for isolation
        self.assertTrue(path.name.startswith("testjob123_"))
        data = path.read_bytes()
        self.assertEqual(data, MINIMAL_PNG)
        # Metadata sidecar should exist and also be prefixed
        meta = path.with_suffix(".txt")
        self.assertTrue(meta.exists())
        self.assertTrue(meta.name.startswith("testjob123_"))
        content = meta.read_text()
        self.assertIn("test_shot", content)
        self.assertIn("testjob123", content)

    def test_generate_video_no_ffmpeg(self):
        import logging
        logger = logging.getLogger("test")
        # Create two dummy screenshots that match the job_id prefix
        d = Path("artifacts/screenshots")
        (d / "testjob_a_1.png").write_bytes(MINIMAL_PNG)
        (d / "testjob_b_2.png").write_bytes(MINIMAL_PNG)
        # Also drop an unrelated screenshot that must be ignored
        (d / "otherjob_x_9.png").write_bytes(MINIMAL_PNG)
        with patch("subprocess.run", side_effect=FileNotFoundError("ffmpeg")):
            result = generate_video("testjob", logger)
            self.assertIsNone(result)

    def test_generate_video_insufficient_screenshots(self):
        import logging
        logger = logging.getLogger("test")
        result = generate_video("testjob", logger)
        self.assertIsNone(result)

    def test_generate_video_ignores_other_jobs(self):
        """Video generation must only consider screenshots for the requested job_id."""
        import logging
        logger = logging.getLogger("test")
        d = Path("artifacts/screenshots")
        # Only one matching screenshot → should refuse
        (d / "myjob_start_1.png").write_bytes(MINIMAL_PNG)
        # Plenty of other jobs' screenshots
        for i in range(5):
            (d / f"other_{i}.png").write_bytes(MINIMAL_PNG)
        result = generate_video("myjob", logger)
        self.assertIsNone(result)

    @patch("agents.one_job.time.sleep")
    def test_run_job_returns_expected_structure(self, mock_sleep):
        """run_job should produce a result dict with required keys and a demo output file."""
        result = run_job("unit-test-task")
        self.assertIsInstance(result, dict)
        for key in (
            "task", "job_id", "log", "screenshots", "video",
            "demo_output", "success", "duration_seconds", "artifacts_dir",
        ):
            self.assertIn(key, result)
        self.assertEqual(result["task"], "unit-test-task")
        self.assertTrue(result["success"])
        self.assertTrue(result["job_id"])
        self.assertTrue(Path(result["log"]).exists())
        self.assertGreaterEqual(len(result["screenshots"]), 1)
        # Every screenshot path must belong to this job
        for s in result["screenshots"]:
            self.assertIn(result["job_id"], Path(s).name)
        # demo_output should exist
        self.assertIsNotNone(result["demo_output"])
        self.assertTrue(Path(result["demo_output"]).exists())
        content = Path(result["demo_output"]).read_text()
        self.assertIn("unit-test-task", content)
        self.assertIn(result["job_id"], content)
        self.assertIsInstance(result["duration_seconds"], (int, float))
        self.assertGreaterEqual(result["duration_seconds"], 0)
        self.assertEqual(result["artifacts_dir"], str(Path("artifacts").resolve()))
        mock_sleep.assert_called()

        # result.json should exist and match
        self.assertIn("result_json", result)
        rj = Path(result["result_json"])
        self.assertTrue(rj.exists())
        loaded = json.loads(rj.read_text())
        self.assertEqual(loaded["task"], "unit-test-task")
        self.assertEqual(loaded["job_id"], result["job_id"])
        self.assertTrue(loaded["success"])
        self.assertIn("artifacts_dir", loaded)

    @patch("agents.one_job.time.sleep", side_effect=RuntimeError("simulated agent failure"))
    def test_run_job_handles_exceptions(self, mock_sleep):
        """Exceptions in agent logic should yield success=False and still return artifacts."""
        result = run_job("failing-task")
        self.assertIsInstance(result, dict)
        self.assertFalse(result["success"])
        self.assertIn("error", result)
        self.assertIn("simulated agent failure", result["error"])
        self.assertTrue(Path(result["log"]).exists())
        # Should still have captured at least the start screenshot
        self.assertGreaterEqual(len(result["screenshots"]), 1)
        self.assertIn("duration_seconds", result)
        self.assertGreaterEqual(result["duration_seconds"], 0)
        self.assertIn("artifacts_dir", result)

        # result.json still written on failure
        self.assertIn("result_json", result)
        self.assertTrue(Path(result["result_json"]).exists())


if __name__ == "__main__":
    unittest.main()
