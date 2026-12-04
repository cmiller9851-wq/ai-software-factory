# Agents

Each agent is a self-contained job that runs on its own machine.

## one_job.py

The starter template. Features:

- Structured logging to `artifacts/logs/` (timestamped files + console)
- Real minimal PNG screenshot placeholders (plus text sidecars) under `artifacts/screenshots/`
- Optional video generation via ffmpeg using a robust concat list
- Timing, success/error status, and artifact paths returned as a dict
- Simple unit tests in `tests/test_one_job.py`

Extend it with:

- Real LLM calls (Claude, Grok, GPT, local models)
- Git operations
- Test running
- PR creation via GitHub API
- Desktop screenshots + video recording on the cloud machine (replace `take_screenshot`)

## Scaling

Copy this template for specialized agents (frontend, backend, tests, docs, review).
Orchestrator assigns jobs and collects artifacts.
