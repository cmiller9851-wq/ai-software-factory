#!/usr/bin/env python3
"""Simple unit tests for agents/one_job.py helpers."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.one_job import take_screenshot, generate_video, MINIMAL_PNG, SOLID_RED_PNG, run_job
from orchestrator.job_queue import SimpleJobQueue


class TestOneJob(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orig_cwd = Path.cwd()
        os_chdir = Path(self.tmp.name)
        (os_chdir / "artifacts" / "screenshots").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "videos").mkdir(parents=True, exist_ok=True)
        (os_chdir / "artifacts" / "logs").mkdir(parents=True, exist_ok=True)
        os.chdir(self.tmp.name)

    def tearDown(self):
        os.chdir(self.orig_cwd)
        self.tmp.cleanup()

    def test_take_screenshot_creates_valid_png(self):
        path = take_screenshot("test_shot")
        self.assertTrue(path.exists())
        self.assertEqual(path.suffix, ".png")
        data = path.read_bytes()
        self.assertEqual(data, MINIMAL_PNG)
        meta = path.with_suffix(".txt")
        self.assertTrue(meta.exists())
        content = meta.read_text()
        self.assertIn("test_shot", content)

    def test_take_screenshot_solid_png(self):
        path = take_screenshot("solid_shot", solid=True)
        self.assertTrue(path.exists())
        self.assertEqual(path.read_bytes(), SOLID_RED_PNG)
        meta = path.with_suffix(".txt")
        self.assertIn("solid-color", meta.read_text())

    def test_generate_video_no_ffmpeg(self):
        d = Path("artifacts/screenshots")
        (d / "a.png").write_bytes(MINIMAL_PNG)
        (d / "b.png").write_bytes(MINIMAL_PNG)
        with patch("subprocess.run", side_effect=FileNotFoundError("ffmpeg")):
            result = generate_video()
            self.assertIsNone(result)

    def test_generate_video_insufficient_screenshots(self):
        result = generate_video()
        self.assertIsNone(result)

    @patch("agents.one_job.time.sleep")
    def test_run_job_returns_expected_structure(self, mock_sleep):
        result = run_job("unit-test-task")
        self.assertIsInstance(result, dict)
        for key in ("task", "job_id", "log", "screenshots", "video", "demo_output", "success"):
            self.assertIn(key, result)
        self.assertEqual(result["task"], "unit-test-task")
        self.assertTrue(result["success"])
        self.assertTrue(Path(result["log"]).exists())
        self.assertGreaterEqual(len(result["screenshots"]), 1)
        self.assertIsNotNone(result["demo_output"])
        self.assertTrue(Path(result["demo_output"]).exists())
        content = Path(result["demo_output"]).read_text()
        self.assertIn("unit-test-task", content)
        self.assertIn(result["job_id"], content)
        mock_sleep.assert_called()

    def test_job_queue_summary(self):
        def fake_runner(task: str) -> dict:
            return {"task": task, "job_id": "test", "success": True}

        q = SimpleJobQueue(runner=fake_runner)
        q.enqueue("task-a")
        q.enqueue("task-b")
        self.assertEqual(q.pending(), 2)
        q.run_all()
        summary = q.summary()
        self.assertEqual(summary["completed"], 2)
        self.assertEqual(summary["succeeded"], 2)
        self.assertEqual(summary["failed"], 0)
        self.assertEqual(summary["pending"], 0)


if __name__ == "__main__":
    unittest.main()
