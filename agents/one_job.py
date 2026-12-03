#!/usr/bin/env python3
"""
One Job Agent Template

Runs a single coding task, captures logs, screenshots, and (optionally) video.
This is the seed for the software factory.
"""

import argparse
import base64
import logging
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
import uuid

# Minimal valid 1x1 PNG (transparent pixel) for robust placeholders
MINIMAL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)

# Setup logging
LOG_DIR = Path("artifacts/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
log_file = LOG_DIR / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("one_job")

# Global screenshot counter for sequential naming (enables reliable video generation)
_screenshot_counter = 0


def take_screenshot(name: str) -> Path:
    """Capture a screenshot placeholder as a valid PNG.

    In a real cloud machine with a desktop, replace the body with:
        subprocess.run(["scrot", str(path)], check=False)
    or Playwright / ffmpeg screen capture.
    """
    global _screenshot_counter
    screenshot_dir = Path("artifacts/screenshots")
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    _screenshot_counter += 1
    # Sequential name so ffmpeg -i screenshot_%03d.png works
    filename = f"screenshot_{_screenshot_counter:03d}_{name}.png"
    path = screenshot_dir / filename

    try:
        path.write_bytes(MINIMAL_PNG)
        logger.info(f"Screenshot saved (placeholder PNG): {path}")
    except Exception as e:
        logger.error(f"Failed to write screenshot {path}: {e}")
        # Fallback to text marker so the pipeline never dies
        path = path.with_suffix(".txt")
        path.write_text(f"Screenshot placeholder for {name} at {datetime.now()}\nError: {e}")
        logger.warning(f"Wrote text fallback instead: {path}")

    return path


def generate_video() -> Optional[Path]:
    """Turn sequential screenshots into a short video using ffmpeg (if available)."""
    screenshot_dir = Path("artifacts/screenshots")
    screenshots = sorted(screenshot_dir.glob("screenshot_*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough screenshots for video (need >= 2)")
        return None

    video_dir = Path("artifacts/videos")
    video_dir.mkdir(parents=True, exist_ok=True)
    video_path = video_dir / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

    concat_file = screenshot_dir / "concat.txt"
    try:
        with concat_file.open("w") as f:
            for ss in screenshots:
                # Escape single quotes for ffmpeg
                safe = str(ss.resolve()).replace("'", "'\\''")
                f.write(f"file '{safe}'\n")
                f.write("duration 1\n")  # 1 second per frame

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_file),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-r", "1",
            str(video_path)
        ]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.info(f"Video generated: {video_path}")
        return video_path
    except FileNotFoundError:
        logger.warning("ffmpeg not found in PATH; skipping video generation")
        return None
    except subprocess.CalledProcessError as e:
        logger.warning(f"ffmpeg failed (exit {e.returncode}): {e.stderr[:500] if e.stderr else 'no stderr'}")
        return None
    except Exception as e:
        logger.warning(f"Video generation failed: {e}")
        return None
    finally:
        if concat_file.exists():
            concat_file.unlink(missing_ok=True)


def run_job(task: str) -> Dict[str, Any]:
    job_id = str(uuid.uuid4())[:8]
    logger.info(f"Starting job [{job_id}]: {task}")
    take_screenshot("start")

    # === YOUR AGENT LOGIC GOES HERE ===
    # Examples:
    # - Use Claude Code / Codex CLI
    # - Call an LLM API and apply patches
    # - Run tests, commit, open PR
    #
    # For now, a demo step:
    logger.info(f"[{job_id}] Agent is thinking...")
    time.sleep(0.5)
    take_screenshot("thinking")

    logger.info(f"[{job_id}] Agent is coding...")
    # Simulate work
    demo_path = Path("artifacts/demo_output.md")
    demo_path.parent.mkdir(parents=True, exist_ok=True)
    demo_path.write_text(
        f"# Job Result\n\n"
        f"Job ID: {job_id}\n"
        f"Task: {task}\n\n"
        f"Completed at {datetime.now().isoformat()}\n"
    )
    take_screenshot("coding")

    logger.info(f"[{job_id}] Job complete")
    take_screenshot("done")

    video = generate_video()
    logger.info(f"[{job_id}] Logs: {log_file}")
    if video:
        logger.info(f"[{job_id}] Video: {video}")

    screenshots = list(Path("artifacts/screenshots").glob("*"))
    return {
        "job_id": job_id,
        "task": task,
        "log": str(log_file),
        "screenshots": [str(p) for p in screenshots],
        "video": str(video) if video else None,
        "demo_output": str(demo_path) if demo_path.exists() else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    args = parser.parse_args()
    result = run_job(args.task)
    print("\n=== JOB RESULT ===")
    for k, v in result.items():
        print(f"{k}: {v}")
