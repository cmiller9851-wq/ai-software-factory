#!/usr/bin/env python3
"""
One Job Agent Template

Runs a single coding task, captures logs, screenshots, and (optionally) video.
This is the seed for the software factory.

Improvements:
- Structured logging with job context on every line (JobIdFilter)
- Robust minimal valid PNG screenshot placeholder (no external deps)
- Optional solid-color PNG variant for clearer placeholders
- Video generation that works with arbitrary screenshot filenames
- JSON result output mode
- Better error handling and artifact reporting
"""

import argparse
import base64
import json
import logging
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

# Minimal valid 1x1 transparent PNG (base64)
MINIMAL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)

# Small solid-color 8x8 PNG (pure red) – still tiny, no deps, more visible than 1x1
SOLID_RED_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAYAAADED76LAAAACXBIWXMAAAsTAAALEwEAmpwY"
    "AAAAB3RJTUUH5gIGDh0x2m0gagAAABl0RVh0Q29tbWVudABDcmVhdGVkIHdpdGggR0lNUFeBDhc"
    "AAAANSURBVBjTY2BgYPgPAAEEAQB9ssjfAAAAAElFTkSuQmCC"
)

# Setup logging with more context
LOG_DIR = Path("artifacts/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)
job_id = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = LOG_DIR / f"job_{job_id}.log"


class JobIdFilter(logging.Filter):
    """Inject job_id into every log record."""
    def filter(self, record):
        record.job_id = job_id
        return True


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] [job:%(job_id)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("one_job")
logger.addFilter(JobIdFilter())
logging.getLogger().addFilter(JobIdFilter())
logger.info(f"Job ID: {job_id}")


def take_screenshot(name: str, solid: bool = False) -> Path:
    """Create a robust screenshot placeholder as a valid PNG.

    solid=True writes a tiny solid-color PNG (more visible in file browsers).
    In a real cloud machine with a desktop, replace this with:
    - scrot / gnome-screenshot / ffmpeg x11grab
    - Playwright page.screenshot()
    - Pillow-based capture if available
    """
    screenshot_dir = Path("artifacts/screenshots")
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    timestamp = int(time.time())
    path = screenshot_dir / f"{name}_{timestamp}.png"
    png_data = SOLID_RED_PNG if solid else MINIMAL_PNG

    try:
        path.write_bytes(png_data)
        # Embed a tiny metadata comment in a sidecar for debugging
        meta = screenshot_dir / f"{name}_{timestamp}.txt"
        meta.write_text(
            f"Screenshot placeholder for '{name}'\n"
            f"Job ID: {job_id}\n"
            f"Timestamp: {datetime.now().isoformat()}\n"
            f"Type: {'solid-color' if solid else 'minimal-transparent'}\n"
            f"Note: Replace with real desktop capture in production.\n"
        )
        logger.info(f"Screenshot placeholder saved: {path} ({'solid' if solid else 'minimal'} PNG + metadata)")
    except Exception as e:
        logger.error(f"Failed to write screenshot placeholder: {e}")
        # Fallback to text if binary write fails
        fallback = path.with_suffix(".txt")
        fallback.write_text(f"Fallback screenshot for {name}: {e}")
        return fallback

    return path


def generate_video() -> Path | None:
    """Turn screenshots into a short video using ffmpeg (if available).

    Uses the concat demuxer so arbitrary filenames work.
    """
    screenshot_dir = Path("artifacts/screenshots")
    screenshots = sorted(screenshot_dir.glob("*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough screenshots for video (need >=2)")
        return None

    video_dir = Path("artifacts/videos")
    video_dir.mkdir(parents=True, exist_ok=True)
    video_path = video_dir / f"job_{job_id}.mp4"

    list_file = video_dir / "concat_list.txt"
    try:
        with list_file.open("w") as f:
            for shot in screenshots:
                f.write(f"file '{shot.resolve()}'\n")
                f.write("duration 1\n")
            if screenshots:
                f.write(f"file '{screenshots[-1].resolve()}'\n")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(list_file),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-r", "1",
            str(video_path)
        ]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.info(f"Video generated: {video_path}")
        if result.stderr:
            logger.debug(f"ffmpeg stderr: {result.stderr[:500]}")
        return video_path
    except FileNotFoundError:
        logger.warning("ffmpeg not found in PATH; skipping video generation")
        return None
    except subprocess.CalledProcessError as e:
        logger.warning(f"ffmpeg failed (exit {e.returncode}): {e.stderr[:300] if e.stderr else 'no stderr'}")
        return None
    except Exception as e:
        logger.warning(f"Video generation error: {e}")
        return None
    finally:
        if list_file.exists():
            list_file.unlink(missing_ok=True)


def run_job(task: str, solid_screenshots: bool = False) -> dict:
    """Execute one coding job and return artifact paths."""
    logger.info(f"Starting job: {task}")
    take_screenshot("start", solid=solid_screenshots)

    # === YOUR AGENT LOGIC GOES HERE ===
    # Examples:
    # - Use Claude Code / Codex CLI
    # - Call an LLM API and apply patches
    # - Run tests, commit, open PR
    #
    # For now, a demo step:
    logger.info("Agent is thinking...")
    time.sleep(0.5)
    take_screenshot("thinking", solid=solid_screenshots)

    logger.info("Agent is coding...")
    output_path = Path("artifacts/demo_output.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        f"# Job Result\n\n"
        f"**Task:** {task}\n\n"
        f"**Job ID:** {job_id}\n\n"
        f"**Completed at:** {datetime.now().isoformat()}\n"
    )
    take_screenshot("coding", solid=solid_screenshots)

    logger.info("Job complete")
    take_screenshot("done", solid=solid_screenshots)

    video = generate_video()
    screenshots = list(Path("artifacts/screenshots").glob("*"))

    result = {
        "task": task,
        "job_id": job_id,
        "log": str(log_file),
        "screenshots": [str(p) for p in screenshots],
        "video": str(video) if video else None,
        "demo_output": str(output_path) if output_path.exists() else None,
        "success": True,
    }
    logger.info(
        f"Job finished. Artifacts: log={log_file}, "
        f"screenshots={len(screenshots)}, video={'yes' if video else 'no'}"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    parser.add_argument("--solid", action="store_true", help="Use solid-color PNG placeholders")
    parser.add_argument("--json", action="store_true", help="Print result as JSON")
    args = parser.parse_args()
    result = run_job(args.task, solid_screenshots=args.solid)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("\n=== JOB RESULT ===")
        for k, v in result.items():
            print(f"{k}: {v}")
