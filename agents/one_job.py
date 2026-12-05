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
import uuid
from datetime import datetime
from pathlib import Path

# Optional: real screenshots if Pillow is installed
try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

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

# Global screenshot counter for sequential naming (required by ffmpeg)
_screenshot_counter = 0


def take_screenshot(name: str, job_id: str = "") -> Path:
    """Capture a screenshot (real PNG if Pillow available, else robust placeholder).

    Names files sequentially as screenshot_001.png, screenshot_002.png, ...
    so that generate_video can consume them with ffmpeg's %03d pattern.
    """
    global _screenshot_counter
    _screenshot_counter += 1
    screenshot_dir = Path("artifacts/screenshots")
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    path = screenshot_dir / f"screenshot_{_screenshot_counter:03d}.png"

    if HAS_PIL:
        # Generate a simple colored PNG with the step name and timestamp
        img = Image.new("RGB", (800, 600), color=(30, 30, 46))
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.load_default()
        except Exception:
            font = None
        text = f"{name.upper()}\nJob: {job_id}\n{datetime.now().isoformat(timespec='seconds')}"
        draw.text((40, 40), text, fill=(255, 255, 255), font=font)
        img.save(path)
        logger.info(f"Real PNG screenshot saved: {path} ({name})")
    else:
        # Robust text placeholder that is still a valid .png path for later tools
        path.write_text(
            f"Screenshot placeholder\n"
            f"step={name}\n"
            f"job_id={job_id}\n"
            f"timestamp={datetime.now().isoformat()}\n"
            f"Install Pillow for real images: pip install pillow\n"
        )
        logger.info(f"Placeholder screenshot saved: {path} ({name})")

    return path


def generate_video(job_id: str = "") -> Path | None:
    """Turn sequential screenshots into a short video using ffmpeg (if available)."""
    screenshots = sorted(Path("artifacts/screenshots").glob("screenshot_*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough screenshots for video (need >= 2)")
        return None

    video_dir = Path("artifacts/videos")
    video_dir.mkdir(parents=True, exist_ok=True)
    video_path = video_dir / f"job_{job_id or datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

    # Use the sequential pattern that take_screenshot produces
    cmd = [
        "ffmpeg", "-y",
        "-framerate", "1",
        "-i", "artifacts/screenshots/screenshot_%03d.png",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(video_path),
    ]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.info(f"Video generated: {video_path}")
        return video_path
    except FileNotFoundError:
        logger.warning("ffmpeg not found in PATH; skipping video generation")
        return None
    except subprocess.CalledProcessError as e:
        logger.warning(f"ffmpeg failed (exit {e.returncode}): {e.stderr[:500]}")
        return None
    except Exception as e:
        logger.warning(f"Unexpected error generating video: {e}")
        return None


def run_job(task: str) -> dict:
    """Run a single agent job and return artifact paths."""
    job_id = uuid.uuid4().hex[:8]
    logger.info(f"Starting job {job_id}: {task}")
    take_screenshot("start", job_id)

    # === YOUR AGENT LOGIC GOES HERE ===
    # Examples:
    # - Use Claude Code / Codex CLI
    # - Call an LLM API and apply patches
    # - Run tests, commit, open PR
    #
    # For now, a demo step:
    logger.info(f"[{job_id}] Agent is thinking...")
    time.sleep(0.5)
    take_screenshot("thinking", job_id)

    logger.info(f"[{job_id}] Agent is coding...")
    # Simulate work
    demo_path = Path("artifacts/demo_output.md")
    demo_path.write_text(
        f"# Job Result\n\n"
        f"Job ID: {job_id}\n"
        f"Task: {task}\n\n"
        f"Completed at {datetime.now().isoformat()}\n"
    )
    take_screenshot("coding", job_id)

    logger.info(f"[{job_id}] Job complete")
    take_screenshot("done", job_id)

    video = generate_video(job_id)
    logger.info(f"[{job_id}] Logs: {log_file}")
    if video:
        logger.info(f"[{job_id}] Video: {video}")

    return {
        "job_id": job_id,
        "task": task,
        "log": str(log_file),
        "screenshots": [str(p) for p in sorted(Path("artifacts/screenshots").glob("screenshot_*.png"))],
        "video": str(video) if video else None,
        "demo_output": str(demo_path),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    args = parser.parse_args()
    result = run_job(args.task)
    print("\n=== JOB RESULT ===")
    for k, v in result.items():
        print(f"{k}: {v}")
