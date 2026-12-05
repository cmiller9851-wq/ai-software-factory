#!/usr/bin/env python3
"""
Orchestrator sketch — expand this into the real coordinator.

Responsibilities (planned):
- Maintain a job queue (from GitHub issues, PRD slices, or internal tasks)
- Assign jobs to available agent machines / containers
- Collect artifacts (logs, screenshots, videos, diffs)
- Enforce budget / token limits
- Apply human gates for high-risk changes
- Feed results back into the next planning cycle
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import json

@dataclass
class Job:
    id: str
    task: str
    status: str = "queued"  # queued | running | done | failed
    assigned_agent: Optional[str] = None
    artifacts: dict = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

class Orchestrator:
    def __init__(self, queue_path: Path = Path("artifacts/queue.json")):
        self.queue_path = queue_path
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)
        self.jobs: List[Job] = self._load()

    def _load(self) -> List[Job]:
        if not self.queue_path.exists():
            return []
        try:
            data = json.loads(self.queue_path.read_text())
            return [Job(**j) for j in data]
        except Exception:
            return []

    def _save(self):
        self.queue_path.write_text(json.dumps([j.__dict__ for j in self.jobs], indent=2))

    def enqueue(self, task: str) -> Job:
        job = Job(id=f"job_{len(self.jobs)+1}_{int(datetime.utcnow().timestamp())}", task=task)
        self.jobs.append(job)
        self._save()
        return job

    def next_ready(self) -> Optional[Job]:
        for job in self.jobs:
            if job.status == "queued":
                return job
        return None

    def mark_running(self, job: Job, agent: str):
        job.status = "running"
        job.assigned_agent = agent
        self._save()

    def complete(self, job: Job, artifacts: dict):
        job.status = "done"
        job.artifacts = artifacts
        self._save()

    def summary(self) -> dict:
        return {
            "total": len(self.jobs),
            "queued": sum(1 for j in self.jobs if j.status == "queued"),
            "running": sum(1 for j in self.jobs if j.status == "running"),
            "done": sum(1 for j in self.jobs if j.status == "done"),
            "failed": sum(1 for j in self.jobs if j.status == "failed"),
        }

if __name__ == "__main__":
    orch = Orchestrator()
    print("Current queue summary:", orch.summary())
    demo = orch.enqueue("Implement login page with tests")
    print("Enqueued:", demo)
    print("Next ready:", orch.next_ready())
