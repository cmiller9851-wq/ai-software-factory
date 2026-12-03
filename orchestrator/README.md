# Orchestrator (coming next)

Will manage:

- Job queue (simple Redis / SQLite / file-based to start)
- Agent fleets (spin up one_job.py instances)
- Cloud machine provisioning (per agent)
- Budget / token tracking
- Artifact collection (logs, screenshots, videos)
- Human gates for high-risk changes

## Minimal sketch

```python
# orchestrator/coordinator.py (future)
def enqueue(task: str) -> str:
    job_id = uuid.uuid4().hex[:8]
    # persist to queue
    return job_id

def run_next():
    task = dequeue()
    # subprocess or remote call
    subprocess.run(["python", "agents/one_job.py", "--task", task])
    collect_artifacts()
```

Start by running `agents/one_job.py` multiple times, then build the coordinator.
