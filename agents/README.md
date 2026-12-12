# Agents

Each agent is a self-contained job that runs on its own machine.

## one_job.py

The starter template for a single coding job. Features:

- Structured logging with job ID and dual handlers (file + console)
- Configurable log level via ONE_JOB_LOG_LEVEL env var
- Configurable artifact root via ONE_JOB_ARTIFACTS_DIR env var (default: artifacts)
- Robust screenshot placeholder that writes a **valid minimal PNG** (plus metadata sidecar, with magic-byte validation)
- Video generation via ffmpeg concat demuxer (works with arbitrary filenames)
- Exception-safe `run_job` that always returns a result dict (`success=False` on errors, with error message)
- Job duration tracking (`duration_seconds` in the result dict and logs)
- Clear artifact reporting (logs, screenshots, optional video, demo output)

### Extending

Replace the placeholder logic with:

- Real LLM calls (Claude, Grok, GPT, local models)
- Git operations and PR creation via GitHub API
- Test running
- Desktop screenshots + video recording on the cloud machine (scrot, Playwright, etc.)

## Scaling

Copy this template for specialized agents (frontend, backend, tests, docs, review).
The orchestrator assigns jobs and collects artifacts from `artifacts/` (or the configured root).

## Tests

Run the unit tests with:

```bash
python -m unittest tests/test_one_job.py -v
```
