#!/usr/bin/env python3
"""
One Job Agent Template

Runs a single coding task, captures logs, screenshots, and (optionally) video.
This is the seed for the software factory.

Improvements:
- Structured logging with job ID and better error context
- Robust screenshot: prefers Pillow-generated PNG with overlay text, falls back cleanly
- Safer subprocess and filesystem handling
"""

import argparse
import logging
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

# Setup logging early
LOG_DIR = Path("artifacts/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

def setup_logger(job_id: str) -> logging.Logger:
    log_file = LOG_DIR / f"job_{job_id}.log"
    logger = logging.getLogger(f"one_job.{job_id}")
    logger.setLevel(logging.INFO)
    # Avoid duplicate handlers if re-imported
    if not logger.handlers:
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] [%(name)s] %(message)s")
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
    return logger, log_file

def take_screenshot(name: str, logger: logging.Logger) -> Path:
    """
    Capture a screenshot.
    Prefer a real PNG generated with Pillow (if available) that includes a text overlay
    with the step name and timestamp. Fall back to a plain-text placeholder file.
    """
    screenshot_dir = Path("artifacts/screenshots")
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    timestamp = int(time.time())
    path = screenshot_dir / f"{name}_{timestamp}.png"

    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (800, 600), color=(30, 30, 46))
        draw = ImageDraw.Draw(img)
        # Try a basic font; fall back if unavailable
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
        except Exception:
            font = ImageFont.load_default()
        text = f"Step: {name}\nTime: {datetime.now().isoformat()}\nJob artifact placeholder"
        draw.multiline_text((40, 40), text, fill=(255, 255, 255), font=font)
        img.save(path)
        logger.info(f"Real PNG screenshot saved: {path}")
    except ImportError:
        # Pillow not installed — write an informative text placeholder
        path = path.with_suffix(".txt")
        path.write_text(
            f"Screenshot placeholder for step '{name}'\n"
            f"Captured at: {datetime.now().isoformat()}\n"
            f"Install pillow for real PNGs.\n"
        )
        logger.info(f"Text placeholder screenshot saved: {path}")
    except Exception as e:
        logger.warning(f"Screenshot generation failed ({e}); writing minimal placeholder")
        path.write_text(f"Fallback placeholder for {name} at {datetime.now()}")

    return path

def generate_video(logger: logging.Logger) -> Optional[Path]:
    """
    Turn screenshots into a short video using ffmpeg (if available).
    Note: current glob assumes sequential naming; a production version should
    rename or use a concat demuxer for arbitrary filenames.
    """
    screenshots = sorted(Path("artifacts/screenshots").glob("*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough PNG screenshots for video (need >=2)")
        return None

    video_dir = Path("artifacts/videos")
    video_dir.mkdir(parents=True, exist_ok=True)
    video_path = video_dir / f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

    # Simple approach: use the first few screenshots with a pattern if possible
    # For robustness we try and fall back gracefully
    cmd = [
        "ffmpeg", "-y", "-framerate", "1",
        "-pattern_type", "glob", "-i", "artifacts/screenshots/*.png",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-vf", "scale=800:600",
        str(video_path)
    ]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=60)
        logger.info(f"Video generated: {video_path}")
        return video_path
    except FileNotFoundError:
        logger.warning("ffmpeg not found in PATH; skipping video")
    except subprocess.CalledProcessError as e:
        logger.warning(f"ffmpeg failed: {e.stderr[:500] if e.stderr else e}")
    except Exception as e:
        logger.warning(f"Video generation error: {e}")
    return None

def run_job(task: str) -> dict:
    job_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    logger, log_file = setup_logger(job_id)
    logger.info(f"Starting job: {task}")
    logger.info(f"Job ID: {job_id}")

    screenshots = []
    try:
        screenshots.append(take_screenshot("start", logger))

        # === YOUR AGENT LOGIC GOES HERE ===
        # Examples:
        # - Use Claude Code / Codex / Grok CLI
        # - Call an LLM API and apply patches
        # - Run tests, commit, open PR via GitHub API
        #
        logger.info("Agent is thinking...")
        time.sleep(0.5)
        screenshots.append(take_screenshot("thinking", logger))

        logger.info("Agent is coding...")
        demo_path = Path("artifacts/demo_output.md")
        demo_path.parent.mkdir(parents=True, exist_ok=True)
        demo_path.write_text(
            f"# Job Result\n\nTask: {task}\n\nCompleted at {datetime.now().isoformat()}\nJob ID: {job_id}\n"
        )
        screenshots.append(take_screenshot("coding", logger))

        logger.info("Job complete")
        screenshots.append(take_screenshot("done", logger))

        video = generate_video(logger)
        logger.info(f"Logs written to: {log_file}")
        if video:
            logger.info(f"Video: {video}")

        return {
            "task": task,
            "job_id": job_id,
            "log": str(log_file),
            "screenshots": [str(s) for s in screenshots],
            "video": str(video) if video else None,
            "status": "success"
        }
    except Exception as e:
        logger.exception(f"Job failed: {e}")
        return {
            "task": task,
            "job_id": job_id,
            "log": str(log_file),
            "screenshots": [str(s) for s in screenshots],
            "video": None,
            "status": "error",
            "error": str(e)
        }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    args = parser.parse_args()
    result = run_job(args.task)
    print("\n=== JOB RESULT ===")
    print(result)
