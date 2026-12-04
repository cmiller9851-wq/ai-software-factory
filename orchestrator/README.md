# Orchestrator (coming next)

Will manage:

- Job queue
- Agent fleets
- Cloud machine provisioning (per agent)
- Budget / token tracking
- Artifact collection (logs, screenshots, videos)
- Human gates for high-risk changes

## Quick start sketch

```python
from agents.one_job import run_job

# Example: fan-out a few independent tasks
tasks = [
    "Add unit tests for the auth module",
    "Update README with deployment steps",
    "Fix the flaky CI job",
]

results = []
for task in tasks:
    print(f"Dispatching: {task}")
    result = run_job(task)
    results.append(result)
    print(f"  -> {result['status']} in {result.get('duration_seconds')}s")

# Later: collect artifacts, open PRs, notify, etc.
```

Start by running `python agents/one_job.py --task "..."` multiple times, then build the coordinator.
