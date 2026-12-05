# Agents

Each agent is a self-contained job that runs on its own machine.

## one_job.py

The starter template. Features:

- Unique `job_id` (8-char hex) included in every log line and artifact
- Sequential screenshots (`screenshot_001.png`, `screenshot_002.png`, ...) so ffmpeg video generation works out of the box
- Real PNG screenshots when Pillow is installed (`pip install pillow`); clean text placeholder otherwise
- Structured result dict with paths to log, screenshots, video, and demo output

Extend it with:

- Real LLM calls (Claude, Grok, GPT, local models)
- Git operations
- Test running
- PR creation via GitHub API
- Desktop screenshots + video recording on the cloud machine (scrot, Playwright, etc.)

## Scaling

Copy this template for specialized agents (frontend, backend, tests, docs, review).
Orchestrator assigns jobs and collects artifacts.
