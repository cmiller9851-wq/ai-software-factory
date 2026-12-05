# Orchestrator (coming next)

Will manage:

- Job queue
- Agent fleets
- Cloud machine provisioning (per agent)
- Budget / token tracking
- Artifact collection (logs, screenshots, videos)
- Human gates for high-risk changes

## Quick start sketch

You can already run multiple one-job agents from a simple coordinator:

```python
# orchestrator/simple_queue.py (sketch)
import subprocess
from pathlib import Path

JOBS = [
    "Add a health-check endpoint",
    "Write unit tests for the auth module",
    "Update the README with setup steps",
]

for i, task in enumerate(JOBS, 1):
    print(f"=== Dispatching job {i}/{len(JOBS)} ===")
    subprocess.run(
        ["python", "agents/one_job.py", "--task", task],
        check=False,
    )
    # Later: collect artifacts/logs, artifacts/videos, push to a dashboard
```

Start by running `agents/one_job.py` multiple times, then evolve this into a real queue + machine provisioner.
