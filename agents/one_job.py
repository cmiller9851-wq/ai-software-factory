#!/usr/bin/env python3
"""
One Job Agent Template

Runs a single coding task, captures logs, screenshots, and (optionally) video.
This is the seed for the software factory.

Improvements:
- Structured logging with job context on every line (JobIdFilter)
- Configurable log level via ONE_JOB_LOG_LEVEL env var
- Configurable artifact root via ONE_JOB_ARTIFACTS_DIR env var
- Robust minimal valid PNG screenshot placeholder with magic-byte validation
- Video generation that works with arbitrary screenshot filenames
- Exception-safe run_job that always returns a result dict (success=False on errors)
- Better error handling and artifact reporting
- Richer metadata sidecar on screenshots for easier debugging
- Job duration tracking (duration_seconds in result + logs)
- Per-run unique job_id (datetime + short UUID, not fixed at import time)
- Machine-readable result.json written for each job (easy for orchestrators to index)
- started_at / finished_at ISO timestamps on every result for observability
- Fleet observability: hostname and python_version included in every result
- JobIdFilter is defensive (defaults job_id so helpers can be called standalone)
"""

import argparse
import base64
import json
import logging
import os
import platform
import socket
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Minimal valid 1x1 transparent PNG (base64)
MINIMAL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Artifact root (configurable)
ARTIFACTS_DIR = Path(os.environ.get("ONE_JOB_ARTIFACTS_DIR", "artifacts")).resolve()


class JobIdFilter(logging.Filter):
    """Inject current job_id into every log record.

    Defaults to 'none' so helpers can be called before _setup_logging
    without causing format errors.
    """
    def __init__(self, job_id: str = "none"):
        super().__init__()
        self.job_id = job_id

    def filter(self, record):
        if not hasattr(record, "job_id"):
            record.job_id = self.job_id
        return True


def _setup_logging(job_id: str) -> tuple[logging.Logger, Path]:
    LOG_DIR = ARTIFACTS_DIR / "logs"
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / f"job_{job_id}.log"

    level_name = os.environ.get("ONE_JOB_LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    # Remove any existing handlers to avoid duplicates in tests / multi-run
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)

    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] [%(name)s] [job:%(job_id)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ],
        force=True,
    )
    logger = logging.getLogger("one_job")
    # Clear previous filters
    for f in list(logger.filters):
        logger.removeFilter(f)
    for f in list(root.filters):
        root.removeFilter(f)

    filt = JobIdFilter(job_id)
    logger.addFilter(filt)
    root.addFilter(filt)
    logger.info(f"Job ID: {job_id} | log level={level_name} | artifacts={ARTIFACTS_DIR}")
    return logger, log_file


def take_screenshot(name: str, job_id: str, logger: logging.Logger) -> Path | None:
    """Create a robust screenshot placeholder as a valid PNG.

    In a real cloud machine with a desktop, replace this with:
    - scrot / gnome-screenshot / ffmpeg x11grab
    - Playwright page.screenshot()
    - Pillow-based capture if available
    """
    # Ensure the logger has a job_id attribute available for the format string
    if not any(isinstance(f, JobIdFilter) for f in logger.filters):
        logger.addFilter(JobIdFilter(job_id))

    screenshot_dir = ARTIFACTS_DIR / "screenshots"
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    timestamp = int(time.time())
    path = screenshot_dir / f"{name}_{timestamp}.png"

    try:
        path.write_bytes(MINIMAL_PNG)
        # Validate magic bytes so we know we wrote a real PNG
        written = path.read_bytes()
        if not written.startswith(PNG_MAGIC):
            raise ValueError("Written file does not start with PNG magic")
        if len(written) < 50:
            raise ValueError(f"PNG too small ({len(written)} bytes)")
        # Embed a tiny metadata comment in a sidecar for debugging
        meta = screenshot_dir / f"{name}_{timestamp}.txt"
        meta.write_text(
            f"Screenshot placeholder for '{name}'\n"
            f"Job ID: {job_id}\n"
            f"Timestamp: {datetime.now(timezone.utc).isoformat()}\n"
            f"Unix: {timestamp}\n"
            f"Size: {len(written)} bytes\n"
            f"Path: {path}\n"
            f"Hostname: {socket.gethostname()}\n"
            f"Python: {platform.python_version()}\n"
            f"Note: Replace with real desktop capture in production.\n"
            f"PNG magic verified: yes\n"
        )
        logger.info(
            f"Screenshot placeholder saved: {path.name} "
            f"({len(written)} bytes, valid PNG + metadata)"
        )
        return path
    except Exception as e:
        logger.error(f"Failed to write screenshot placeholder: {e}")
        # Fallback to text if binary write fails
        try:
            fallback = path.with_suffix(".txt")
            fallback.write_text(f"Fallback screenshot for {name}: {e}\nJob ID: {job_id}")
            logger.warning(f"Wrote text fallback: {fallback}")
            return fallback
        except Exception as e2:
            logger.error(f"Fallback also failed: {e2}")
            return None


def generate_video(job_id: str, logger: logging.Logger) -> Path | None:
    """Turn screenshots into a short video using ffmpeg (if available).

    Uses the concat demuxer so arbitrary filenames work.
    """
    if not any(isinstance(f, JobIdFilter) for f in logger.filters):
        logger.addFilter(JobIdFilter(job_id))

    screenshot_dir = ARTIFACTS_DIR / "screenshots"
    screenshots = sorted(screenshot_dir.glob("*.png"))
    if len(screenshots) < 2:
        logger.info("Not enough screenshots for video (need >=2)")
        return None

    video_dir = ARTIFACTS_DIR / "videos"
    video_dir.mkdir(parents=True, exist_ok=True)
    video_path = video_dir / f"job_{job_id}.mp4"

    # Create a temporary concat list file
    list_file = video_dir / "concat_list.txt"
    try:
        with list_file.open("w") as f:
            for shot in screenshots:
                # ffmpeg concat demuxer requires absolute or properly escaped paths
                f.write(f"file '{shot.resolve()}'\n")
                f.write("duration 1\n")  # 1 second per frame
            # Repeat last file for proper duration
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


def run_job(task: str) -> dict:
    """Execute one coding job and return artifact paths.

    Always returns a dict. Sets success=False if the agent logic raises.
    Includes duration_seconds for observability.
    Writes a machine-readable result.json for easy indexing by orchestrators.
    Includes started_at / finished_at ISO timestamps.
    Adds hostname and python_version for fleet-level observability.
    """
    # Unique job ID per run: timestamp + short UUID to avoid collisions in concurrent fleets
    short_id = uuid.uuid4().hex[:6]
    job_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + f"_{short_id}"
    logger, log_file = _setup_logging(job_id)

    started_at = datetime.now(timezone.utc).isoformat()
    start_time = time.perf_counter()
    logger.info(f"Starting job: {task} (started_at={started_at})")
    take_screenshot("start", job_id, logger)

    success = True
    error_msg = None
    output_path = ARTIFACTS_DIR / "demo_output.md"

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
        take_screenshot("thinking", job_id, logger)

        logger.info("Agent is coding...")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            f"# Job Result\n\n"
            f"**Task:** {task}\n\n"
            f"**Job ID:** {job_id}\n\n"
            f"**Completed at:** {datetime.now(timezone.utc).isoformat()}\n"
        )
        take_screenshot("coding", job_id, logger)

        logger.info("Job complete")
        take_screenshot("done", job_id, logger)
    except Exception as e:
        success = False
        error_msg = str(e)
        logger.exception(f"Job failed: {e}")
        take_screenshot("error", job_id, logger)

    duration = round(time.perf_counter() - start_time, 3)
    finished_at = datetime.now(timezone.utc).isoformat()
    video = generate_video(job_id, logger)
    screenshots = list((ARTIFACTS_DIR / "screenshots").glob("*"))

    result = {
        "task": task,
        "job_id": job_id,
        "log": str(log_file),
        "screenshots": [str(p) for p in screenshots],
        "video": str(video) if video else None,
        "demo_output": str(output_path) if output_path.exists() else None,
        "success": success,
        "duration_seconds": duration,
        "started_at": started_at,
        "finished_at": finished_at,
        "hostname": socket.gethostname(),
        "python_version": platform.python_version(),
    }
    if error_msg:
        result["error"] = error_msg

    # Write machine-readable result for orchestrators
    results_dir = ARTIFACTS_DIR / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    result_path = results_dir / f"job_{job_id}.json"
    try:
        result_path.write_text(json.dumps(result, indent=2))
        logger.info(f"Wrote result.json: {result_path.name}")
        result["result_json"] = str(result_path)
    except Exception as e:
        logger.warning(f"Could not write result.json: {e}")

    logger.info(
        f"Job finished. success={success}, duration={duration}s, "
        f"started_at={started_at}, finished_at={finished_at}, "
        f"hostname={result['hostname']}, python={result['python_version']}, "
        f"artifacts: log={log_file.name}, screenshots={len(screenshots)}, video={'yes' if video else 'no'}"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run one AI coding agent job")
    parser.add_argument("--task", required=True, help="The coding task to perform")
    args = parser.parse_args()
    result = run_job(args.task)
    print("\n=== JOB RESULT ===")
    for k, v in result.items():
        print(f"{k}: {v}")
