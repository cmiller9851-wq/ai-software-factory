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

# Minimal valid 1x1 red PNG (no external dependencies)
MINIMAL_PNG = bytes([
    0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,
    0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,
    0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,
    0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53, 0xDE,
    0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41, 0x54,
    0x08, 0xD7, 0x63, 0xF8, 0xCF, 0xC0, 0x00, 0x00, 0x00, 0x03, 0x00, 0x01,
    0x00, 0x05, 0xFE, 0x02, 0xFE,
    0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82,
])

# Setup logging
LOG_DIR = Path("artifacts/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
log_file = LOG_DIR / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("one_job")

def take_screenshot(name: str) -> Path:
    """Capture a screenshot placeholder as a real minimal PNG plus a text sidecar.
    In a real cloud machine with a desktop, replace with scrot, ffmpeg, or Playwright.
    """
    screenshot_dir = Path("artifacts/screenshots")
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    timestamp = int(time.time())
    png_path = screenshot_dir / f"{name}_{timestamp}.png"
    txt_path = screenshot_dir / f"{name}_{timestamp}.txt"

    png_path.write_bytes(MINIMAL_PNG)
    txt_path.write_text(
        f"Screenshot placeholder for '{name}'\n"
        f"Captured at: {datetime.now().isoformat()}\n"
        f"Replace with real desktop capture in production.\n"
    )
    logger.info("Screenshot saved: %s (and sidecar %s)", png_path, txt_path.name)
    return png_path

def generate_video() -> Path | None:
    """Turn screenshots into a short video using ffmpeg (if available).
    Uses a concat demuxer so filenames do not need to be sequential.
    """
    screenshot_dir = Path("artifacts/screenshots")
    screenshots = sorted(screenshot_dir.glob("*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough screenshots for video (need >=2, have %d)", len(screenshots))
        return None

    video_dir = Path("artifacts/videos")
    video_dir.mkdir(parents=True, exist_ok=True)
    video_path = video_dir / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    concat_file = video_dir / "concat_list.txt"

    # Write concat list for ffmpeg
    with concat_file.open("w") as f:
        for shot in screenshots:
            f.write(f"file '{shot.resolve()}'\n")
            f.write("duration 1\n")
        # Repeat last file for proper duration
        if screenshots:
            f.write(f"file '{screenshots[-1].resolve()}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-vf", "scale=320:240",
        str(video_path),
    ]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.info("Video generated: %s", video_path)
        return video_path
    except FileNotFoundError:
        logger.warning("ffmpeg not found in PATH; skipping video generation")
        return None
    except subprocess.CalledProcessError as e:
        logger.warning("ffmpeg failed (exit %s): %s", e.returncode, e.stderr[:500] if e.stderr else "")
        return None
    except Exception as e:
        logger.warning("Video generation error: %s", e)
        return None
    finally:
        if concat_file.exists():
            concat_file.unlink(missing_ok=True)

def run_job(task: str) -> dict:
    """Execute a single agent job and return artifact paths."""
    start = time.perf_counter()
    logger.info("Starting job: %s", task)
    take_screenshot("start")

    try:
        # === YOUR AGENT LOGIC GOES HERE ===
        # Examples:
        # - Use Claude Code / Codex CLI
        # - Call an LLM API and apply patches
        # - Run tests, commit, open PR
        #
        # For now, a demo step:
        logger.info("Agent is thinking...")
        time.sleep(0.5)
        take_screenshot("thinking")

        logger.info("Agent is coding...")
        output_path = Path("artifacts/demo_output.md")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            f"# Job Result\n\nTask: {task}\n\nCompleted at {datetime.now().isoformat()}\n"
        )
        take_screenshot("coding")

        logger.info("Job complete")
        take_screenshot("done")

        video = generate_video()
        duration = time.perf_counter() - start
        logger.info("Job finished in %.2f seconds", duration)
        logger.info("Logs: %s", log_file)
        if video:
            logger.info("Video: %s", video)

        return {
            "task": task,
            "status": "success",
            "duration_seconds": round(duration, 2),
            "log": str(log_file),
            "screenshots": [str(p) for p in sorted(Path("artifacts/screenshots").glob("*"))],
            "video": str(video) if video else None,
            "output": str(output_path),
        }
    except Exception as e:
        duration = time.perf_counter() - start
        logger.exception("Job failed after %.2f seconds: %s", duration, e)
        take_screenshot("error")
        return {
            "task": task,
            "status": "error",
            "duration_seconds": round(duration, 2),
            "log": str(log_file),
            "error": str(e),
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    args = parser.parse_args()
    result = run_job(args.task)
    print("\n=== JOB RESULT ===")
    for k, v in result.items():
        print(f"{k}: {v}")
