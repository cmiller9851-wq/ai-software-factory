#!/usr/bin/env python3
"""
One Job Agent Template

Runs a single coding task, captures logs, screenshots, and (optionally) video.
This is the seed for the software factory.
"""

import argparse
import logging
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

# Setup logging
LOG_DIR = Path("artifacts/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
log_file = LOG_DIR / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("one_job")

def take_screenshot(name: str):
    """Placeholder for screenshot capture.
    In a real cloud machine with a desktop, use scrot, ffmpeg, or Playwright.
    """
    screenshot_dir = Path("artifacts/screenshots")
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    path = screenshot_dir / f"{name}_{int(time.time())}.png"
    # Example: subprocess.run(["scrot", str(path)], check=False)
    # Or write a placeholder
    path.write_text(f"Screenshot placeholder for {name} at {datetime.now()}")
    logger.info(f"Screenshot saved: {path}")
    return path

def generate_video():
    """Turn screenshots into a short video using ffmpeg (if available)."""
    screenshots = sorted(Path("artifacts/screenshots").glob("*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough screenshots for video")
        return None
    video_path = Path("artifacts/videos") / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    video_path.parent.mkdir(parents=True, exist_ok=True)
    # ffmpeg command (requires ffmpeg installed on the machine)
    cmd = [
        "ffmpeg", "-y", "-framerate", "1",
        "-i", "artifacts/screenshots/screenshot_%03d.png",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        str(video_path)
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        logger.info(f"Video generated: {video_path}")
        return video_path
    except Exception as e:
        logger.warning(f"ffmpeg not available or failed: {e}")
        return None

def run_job(task: str):
    logger.info(f"Starting job: {task}")
    take_screenshot("start")

    # === YOUR AGENT LOGIC GOES HERE ===
    # Examples:
    # - Use Claude Code / Codex CLI
    # - Call an LLM API and apply patches
    # - Run tests, commit, open PR
    #
    # For now, a demo step:
    logger.info("Agent is thinking...")
    time.sleep(1)
    take_screenshot("thinking")

    logger.info("Agent is coding...")
    # Simulate work
    Path("artifacts/demo_output.md").write_text(f"# Job Result\n\nTask: {task}\n\nCompleted at {datetime.now()}\n")
    take_screenshot("coding")

    logger.info("Job complete")
    take_screenshot("done")

    video = generate_video()
    logger.info(f"Logs: {log_file}")
    if video:
        logger.info(f"Video: {video}")

    return {
        "task": task,
        "log": str(log_file),
        "screenshots": list(Path("artifacts/screenshots").glob("*")),
        "video": str(video) if video else None
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    args = parser.parse_args()
    result = run_job(args.task)
    print("\n=== JOB RESULT ===")
    print(result)
