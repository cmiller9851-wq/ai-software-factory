#!/usr/bin/env python3
"""
Minimal in-memory job queue sketch for the AI Software Factory orchestrator.

Demonstrates how the orchestrator can assign tasks to agent runs
and collect results. Not production-ready (no persistence, no isolation).

Improvements:
- Optional max_retries with simple linear backoff logging
- Explicit success flag on every result
- Structured logging of queue depth
- Compact summary() method for success rate and attempt counts
- failed_jobs() helper to retrieve failed results for inspection or re-enqueue
- reenqueue_failed() to put failed tasks back on the queue while preserving history
"""

from collections import deque
from typing import Callable
import logging
import time

logger = logging.getLogger("orchestrator.job_queue")


class SimpleJobQueue:
    """FIFO queue that runs jobs via a provided runner callable."""

    def __init__(self, runner: Callable[[str], dict], max_retries: int = 0):
        """
        runner: callable that accepts a task string and returns a result dict
                (e.g. agents.one_job.run_job)
        max_retries: number of additional attempts after the first failure (default 0)
        """
        self.queue: deque[str] = deque()
        self.runner = runner
        self.results: list[dict] = []
        self.max_retries = max(0, max_retries)

    def enqueue(self, task: str) -> None:
        logger.info(f"Enqueued task: {task} (pending={len(self.queue)+1})")
        self.queue.append(task)

    def run_next(self) -> dict | None:
        if not self.queue:
            logger.info("Queue empty")
            return None
        task = self.queue.popleft()
        logger.info(f"Running task: {task} (retries allowed={self.max_retries})")

        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                result = self.runner(task)
                # Ensure success flag is present
                if "success" not in result:
                    result["success"] = True
                result["attempts"] = attempt + 1
                self.results.append(result)
                logger.info(
                    f"Task completed: {task} -> job_id={result.get('job_id')} "
                    f"(attempt {attempt+1})"
                )
                return result
            except Exception as e:
                last_error = e
                logger.warning(
                    f"Attempt {attempt+1}/{self.max_retries+1} failed for '{task}': {e}"
                )
                if attempt < self.max_retries:
                    # Simple backoff for demo; real systems would use exponential + jitter
                    time.sleep(0.1 * (attempt + 1))

        # All attempts exhausted
        failed = {
            "task": task,
            "error": str(last_error),
            "success": False,
            "attempts": self.max_retries + 1,
        }
        self.results.append(failed)
        logger.error(f"Task failed after {self.max_retries+1} attempts: {task}")
        return failed

    def run_all(self) -> list[dict]:
        """Drain the queue, running every pending job."""
        logger.info(f"Starting run_all; pending={len(self.queue)}")
        while self.queue:
            self.run_next()
        logger.info(f"run_all finished; results={len(self.results)}")
        return self.results

    def pending(self) -> int:
        return len(self.queue)

    def failed_jobs(self) -> list[dict]:
        """Return the list of results where success is False.

        Useful for inspection, alerting, or re-enqueuing failed tasks.
        """
        return [r for r in self.results if not r.get("success", True)]

    def reenqueue_failed(self) -> int:
        """Re-enqueue tasks from currently failed results.

        Leaves the original failed results in self.results for history and inspection.
        Returns the number of tasks that were re-enqueued.
        """
        failed = self.failed_jobs()
        count = 0
        for r in failed:
            task = r.get("task")
            if isinstance(task, str) and task.strip():
                self.enqueue(task)
                count += 1
        logger.info(f"Re-enqueued {count} failed task(s)")
        return count

    def summary(self) -> dict:
        """Return a compact status summary of completed jobs.

        Useful for logging, dashboards, or deciding whether to continue the factory loop.
        """
        total = len(self.results)
        succeeded = sum(1 for r in self.results if r.get("success"))
        failed = total - succeeded
        total_attempts = sum(r.get("attempts", 1) for r in self.results)
        durations = [r.get("duration_seconds") for r in self.results if isinstance(r.get("duration_seconds"), (int, float))]
        avg_duration = round(sum(durations) / len(durations), 3) if durations else None
        return {
            "total_jobs": total,
            "succeeded": succeeded,
            "failed": failed,
            "success_rate": round((succeeded / total), 3) if total else 0.0,
            "total_attempts": total_attempts,
            "pending": self.pending(),
            "avg_duration_seconds": avg_duration,
        }


if __name__ == "__main__":
    # Demo: wire to one_job (requires running from repo root or adjusting path)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from agents.one_job import run_job

    q = SimpleJobQueue(runner=run_job, max_retries=1)
    q.enqueue("Implement a health-check endpoint")
    q.enqueue("Add unit tests for the endpoint")
    print(f"Pending: {q.pending()}")
    results = q.run_all()
    print(f"Completed {len(results)} jobs")
    for r in results:
        status = "OK" if r.get("success") else "FAIL"
        print(f"  - [{status}] {r.get('task')} (job_id={r.get('job_id', 'N/A')}, attempts={r.get('attempts', 1)})")
    print("\nSummary:", q.summary())
    print("Failed jobs:", q.failed_jobs())
    if q.failed_jobs():
        print(f"Re-enqueued: {q.reenqueue_failed()}")
        print(f"Pending after reenqueue: {q.pending()}")
