# Orchestrator (sketch)

Manages the software factory loop:

- **Job queue** — pull open issues or a PRD-derived backlog
- **Agent fleets** — spin up isolated machines (or containers) per agent
- **Cloud machine provisioning** — one agent per machine for isolation
- **Budget / token tracking** — enforce limits per job and overall
- **Artifact collection** — gather logs, screenshots, videos, and test reports from each agent
- **Human gates** — optional approval for high-risk changes (security, architecture)
- **Review loop** — independent reviewers that did not write the code decide merge

## Current seed

Start by running `agents/one_job.py` multiple times (or in parallel on different machines).
Each run drops artifacts under `artifacts/`.

### Simple in-memory queue

`job_queue.py` provides a minimal FIFO queue that accepts a runner callable (with optional `max_retries`)
(e.g. `agents.one_job.run_job`) and collects results. It exposes:

- `summary()` — compact status (counts, success rate, attempts, optional average duration)
- `failed_jobs()` — list of results where success is False (for inspection or re-enqueue)
- `reenqueue_failed()` — put the tasks from current failed results back on the queue (history is preserved)

```python
from orchestrator.job_queue import SimpleJobQueue
from agents.one_job import run_job

q = SimpleJobQueue(runner=run_job)
q.enqueue("Implement a health-check endpoint")
q.enqueue("Add unit tests for the endpoint")
results = q.run_all()
print(q.summary())
# {'total_jobs': 2, 'succeeded': 2, 'failed': 0, 'success_rate': 1.0, 'total_attempts': 2, 'pending': 0, 'avg_duration_seconds': ...}
print(q.failed_jobs())  # []
# If any failed:
# n = q.reenqueue_failed()
# print(f"Re-queued {n} tasks; pending={q.pending()}")
```

This is intentionally simple (no persistence, no isolation, no parallelism).
Use it as a starting point for a real orchestrator.

Next steps:
1. Build a simple queue that assigns tasks to agent instances.
2. Collect and index artifacts after each job.
3. Add a merge gate that checks test results + reviewer signals.
4. Wire to GitHub issues / PRs for full automation.

See `agents/one_job.py` for the single-job contract the orchestrator should call.
