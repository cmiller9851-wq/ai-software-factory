# AI Software Factory

You plan the release. Agents build it. Artifacts (logs, screenshots, videos) come back for review.

## Core components

- **`agents/one_job.py`** — single-job template with structured logging and robust screenshot capture
- **`orchestrator/orchestrator_sketch.py`** — early sketch of the job queue and coordinator
- **`tests/`** — basic tests for the agent template

## Quick start

```bash
python agents/one_job.py --task "Write a unit test for the login form"
```

See `agents/README.md` for details and `orchestrator/README.md` for the planned coordinator.

## Unauthorized-use tracking (fully automated)

- Agents run without manual intervention.
- Notices and Stripe invoice configurations are generated automatically.
- All revenue routes to Cory Miller live Stripe accounts.
- Email updates are sent to cmiller9851@gmail.com for every action.

No manual steps required. Workflows notify by email.

See `orchestrator/scheduled_scan.py` and `.github/workflows/unauthorized-use-scan.yml`.
