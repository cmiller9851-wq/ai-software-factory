# AI Software Factory

You plan the release. The factory builds it.

## Quick start

```bash
# Run one demo job
python agents/one_job.py --task "Implement a health-check endpoint"

# Solid-color screenshot placeholders (more visible)
python agents/one_job.py --task "Add logging" --solid

# JSON result output
python agents/one_job.py --task "Write docs" --json

# Run tests
python -m unittest tests/test_one_job.py -v
```

Artifacts (logs, screenshots, optional video) land in `artifacts/`.

## Structure

- `agents/one_job.py` — single-job template (logging, screenshot placeholder, video, JSON output)
- `orchestrator/` — sketch of the multi-agent coordinator (includes `summary()`)
- `tests/` — unit tests for the agent helpers and queue

## Unauthorized-use tracking (fully automated)

- Agents run without manual intervention.
- Notices and Stripe invoice configurations are generated automatically.
- All revenue routes to Cory Miller live Stripe accounts.
- Email updates are sent to cmiller9851@gmail.com for every action.

No manual steps required. Workflows notify by email.

## Next

See `agents/README.md` and `orchestrator/README.md` for extension points.
