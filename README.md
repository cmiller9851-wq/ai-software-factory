# AI Software Factory

You plan the release. The factory builds it.

## Quick start

```bash
# Run one demo job
python agents/one_job.py --task "Implement a health-check endpoint"

# Run tests
python -m unittest tests/test_one_job.py tests/test_job_queue.py -v
```

Artifacts (logs, screenshots, optional video) land in `artifacts/`.

## Structure

- `agents/one_job.py` — single-job template (structured logging, configurable level, validated PNG placeholder, video)
- `orchestrator/` — sketch of the multi-agent coordinator (job queue with optional retries)
- `tests/` — unit tests for the agent helpers and job queue

## Unauthorized-use tracking (fully automated)

- Agents run without manual intervention.
- Notices and Stripe invoice configurations are generated automatically.
- All revenue routes to Cory Miller live Stripe accounts.
- Email updates are sent to cmiller9851@gmail.com for every action.

No manual steps required. Workflows notify by email.

## Next

See `agents/README.md` and `orchestrator/README.md` for extension points.
