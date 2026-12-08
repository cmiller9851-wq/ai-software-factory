#!/usr/bin/env python3
"""
Minimal in-memory job queue sketch for the AI Software Factory orchestrator.

Demonstrates how the orchestrator can assign tasks to agent runs
and collect results. Not production-ready (no persistence, no isolation).

Additions:
- summary() method for quick status reporting
- success/failure counts
"""

from collections import deque
from typing import Callable, Any
import logging

logger = logging.getLogger("orchestrator.job_queue")


class SimpleJobQueue:
    """FIFO queue that runs jobs via a provided runner callable."""

    def __init__(self, runner: Callable[[str], dict]):
        """
        runner: callable that accepts a task string and returns a result dict
                (e.g. agents.one_job.run_job)
        """
        self.queue: deque[str] = deque()
        self.runner = runner
        self.results: list[dict] = []

    def enqueue(self, task: str) -> None:
        logger.info(f"Enqueued task: {task}")
        self.queue.append(task)

    def run_next(self) -> dict | None:
        if not self.queue:
            logger.info("Queue empty")
            return None
        task = self.queue.popleft()
        logger.info(f"Running task: {task}")
        try:
            result = self.runner(task)
            if isinstance(result, dict):
                result.setdefault("success", True)
            self.results.append(result)
            logger.info(f"Task completed: {task} -> job_id={result.get('job_id')}")
            return result
        except Exception as e:
            logger.error(f"Task failed: {task} - {e}")
            failed = {"task": task, "error": str(e), "success": False}
            self.results.append(failed)
            return failed

    def run_all(self) -> list[dict]:
        """Drain the queue, running every pending job."""
        while self.queue:
            self.run_next()
        return self.results

    def pending(self) -> int:
        return len(self.queue)

    def summary(self) -> dict:
        """Return a compact status summary of completed jobs."""
        total = len(self.results)
        succeeded = sum(1 for r in self.results if r.get("success", True) and "error" not in r)
        failed = total - succeeded
        return {
            "pending": self.pending(),
            "completed": total,
            "succeeded": succeeded,
            "failed": failed,
        }


if __name__ == "__main__":
    # Demo: wire to one_job (requires running from repo root or adjusting path)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from agents.one_job import run_job

    q = SimpleJobQueue(runner=run_job)
    q.enqueue("Implement a health-check endpoint")
    q.enqueue("Add unit tests for the endpoint")
    print(f"Pending: {q.pending()}")
    results = q.run_all()
    print(f"Completed {len(results)} jobs")
    print(f"Summary: {q.summary()}")
    for r in results:
        print(f"  - {r.get('task')} (job_id={r.get('job_id', 'N/A')}, success={r.get('success')})")
