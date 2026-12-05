"""Basic unit test for the one_job agent template."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

# Ensure the agents directory is importable
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agents"))

import one_job  # noqa: E402


class TestOneJob(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.original_cwd = os.getcwd()
        os.chdir(self.tmpdir.name)
        # Reset module-level state that depends on cwd
        one_job.LOG_DIR = Path("artifacts/logs")
        one_job.log_file = one_job.LOG_DIR / "test_job.log"
        one_job._screenshot_counter = 0
        # Reconfigure logging to the new location (optional, but keeps tests clean)
        one_job.LOG_DIR.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        os.chdir(self.original_cwd)
        self.tmpdir.cleanup()

    def test_run_job_creates_artifacts(self):
        """run_job should produce a log, sequential screenshots, and a demo file."""
        result = one_job.run_job("write a hello-world function")

        self.assertIn("job_id", result)
        self.assertEqual(len(result["job_id"]), 8)
        self.assertTrue(Path(result["log"]).exists())
        self.assertTrue(Path(result["demo_output"]).exists())

        screenshots = result["screenshots"]
        self.assertGreaterEqual(len(screenshots), 4)  # start, thinking, coding, done
        for i, shot in enumerate(screenshots, start=1):
            self.assertTrue(shot.endswith(f"screenshot_{i:03d}.png"), f"Expected sequential name, got {shot}")
            self.assertTrue(Path(shot).exists())

        # Video is optional (depends on ffmpeg); just check the key exists
        self.assertIn("video", result)

    def test_take_screenshot_sequential(self):
        """Screenshots must be named screenshot_001.png, screenshot_002.png, ..."""
        one_job._screenshot_counter = 0
        p1 = one_job.take_screenshot("step1", "abc123")
        p2 = one_job.take_screenshot("step2", "abc123")
        self.assertTrue(str(p1).endswith("screenshot_001.png"))
        self.assertTrue(str(p2).endswith("screenshot_002.png"))


if __name__ == "__main__":
    unittest.main()
