#!/usr/bin/env python3
"""
Simple tests for agents/one_job.py

Run with: python -m pytest tests/test_one_job.py -q
or just: python tests/test_one_job.py
"""

import sys
from pathlib import Path
from unittest.mock import patch

# Allow importing from parent
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.one_job import take_screenshot, run_job

def test_take_screenshot_creates_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # Minimal logger
    import logging
    logger = logging.getLogger("test")
    logger.addHandler(logging.NullHandler())

    path = take_screenshot("test_step", logger)
    assert path.exists()
    assert path.stat().st_size > 0
    # Either .png (Pillow) or .txt (fallback)
    assert path.suffix in (".png", ".txt")

def test_run_job_returns_expected_keys(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = run_job("unit test task")
    assert result["status"] in ("success", "error")
    assert "job_id" in result
    assert "log" in result
    assert isinstance(result["screenshots"], list)
    assert Path(result["log"]).exists()

if __name__ == "__main__":
    # Allow running without pytest
    import tempfile
    import shutil
    with tempfile.TemporaryDirectory() as td:
        print("Running basic smoke tests...")
        # Minimal execution
        result = run_job("smoke test")
        print("Result status:", result.get("status"))
        print("Log exists:", Path(result["log"]).exists())
        print("OK")
