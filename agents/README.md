# Agents

Each agent is a self-contained job that runs on its own machine (or container).

## one_job.py

The starter template. Recent improvements:

- Structured logging with unique job IDs
- Robust screenshot capture (Pillow PNG when available, clean text fallback otherwise)
- Better error handling and result reporting

Extend it with:

- Real LLM calls (Claude, Grok, GPT, local models)
- Git operations and PR creation via GitHub API
- Test running and artifact collection
- Desktop screenshots + video recording on the cloud machine

## Running a job

```bash
python agents/one_job.py --task "Add a health-check endpoint"
```

Artifacts land under `artifacts/` (logs, screenshots, optional video, demo output).

## Testing

```bash
python tests/test_one_job.py
# or with pytest
python -m pytest tests/ -q
```

## Scaling

Copy this template for specialized agents (frontend, backend, tests, docs, review).
The orchestrator (see `orchestrator/orchestrator_sketch.py`) assigns jobs and collects artifacts.
