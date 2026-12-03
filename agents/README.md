# Agents

Each agent is a self-contained job that runs on its own machine.

## one_job.py

The starter template. Features:

- Structured logging with job IDs to `artifacts/logs/`
- Robust screenshot placeholders (valid minimal PNGs, sequential naming)
- Optional video generation via ffmpeg (concat demuxer, graceful fallback)
- Demo output artifact
- Simple CLI: `python agents/one_job.py --task "implement feature X"`

Extend it with:

- Real LLM calls (Claude, Grok, GPT, local models)
- Git operations
- Test running
- PR creation via GitHub API
- Desktop screenshots + video recording on the cloud machine (replace `take_screenshot` body)

## Testing

```bash
python -m unittest tests.test_one_job
# or
python -m pytest tests/test_one_job.py -q
```

## Scaling

Copy this template for specialized agents (frontend, backend, tests, docs, review).
Orchestrator assigns jobs and collects artifacts.
