# Orchestrator

Early sketch lives in `orchestrator_sketch.py`.

Will manage:

- Job queue (persisted as JSON for now)
- Agent fleets / cloud machine provisioning (per agent)
- Budget / token tracking
- Artifact collection (logs, screenshots, videos, diffs)
- Human gates for high-risk changes
- Feedback into the next planning cycle

## Try the sketch

```bash
python orchestrator/orchestrator_sketch.py
```

Start by running `agents/one_job.py` multiple times, then grow the coordinator from the sketch.
