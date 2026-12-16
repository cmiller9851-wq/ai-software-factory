# AI Software Factory

You plan the release. The factory builds it.

## Quick start

```bash
# Run one demo job
python agents/one_job.py --task "Implement a health-check endpoint"

# Run tests
python -m unittest tests/test_one_job.py tests/test_job_queue.py -v
```

Artifacts (logs, screenshots, optional video, machine-readable result.json) land in `artifacts/` by default.
Override the root with the `ONE_JOB_ARTIFACTS_DIR` environment variable.
Log level can be set with `ONE_JOB_LOG_LEVEL` (default INFO).
Optional soft max duration (seconds) via `ONE_JOB_MAX_DURATION` — logs a warning and sets `exceeded_max_duration` if the job runs longer (does not hard-kill).

Each job result includes `duration_seconds` for basic observability, lightweight runtime context (`python_version`, `hostname`, `platform`, `artifacts_dir`), and a `results/job_<id>.json` file for easy indexing by orchestrators.

## Structure

- `agents/one_job.py` — single-job template (structured logging, configurable level + artifact dir, validated PNG placeholder, exception-safe run, video, duration tracking, per-run job IDs, result.json, runtime context, soft max-duration)
- `orchestrator/` — sketch of the multi-agent coordinator (job queue with optional retries, summary, and failed_jobs helper)
- `tests/` — unit tests for the agent helpers and job queue

## Unauthorized-use tracking (fully automated)

- Agents run without manual intervention.
- Notices and Stripe invoice configurations are generated automatically.
- All revenue routes to Cory Miller live Stripe accounts.
- Email updates are sent to cmiller9851@gmail.com for every action.

No manual steps required. Workflows notify by email.

## Next

See `agents/README.md` and `orchestrator/README.md` for extension points.
