#!/usr/bin/env python3
"""Unit tests for the orchestrator job queue (retry + success flags + summary + failed_jobs + reenqueue_failed)."""

import unittest
from unittest.mock import Mock

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from orchestrator.job_queue import SimpleJobQueue


class TestSimpleJobQueue(unittest.TestCase):
    def test_successful_run(self):
        runner = Mock(return_value={"task": "ok", "job_id": "1", "success": True})
        q = SimpleJobQueue(runner=runner)
        q.enqueue("do something")
        result = q.run_next()
        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(q.pending(), 0)
        runner.assert_called_once()

    def test_retry_then_success(self):
        # Fail once, then succeed
        runner = Mock(side_effect=[RuntimeError("boom"), {"task": "recovered", "job_id": "2"}])
        q = SimpleJobQueue(runner=runner, max_retries=1)
        q.enqueue("flaky")
        result = q.run_next()
        self.assertTrue(result["success"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(runner.call_count, 2)

    def test_exhausted_retries(self):
        runner = Mock(side_effect=RuntimeError("permanent"))
        q = SimpleJobQueue(runner=runner, max_retries=2)
        q.enqueue("bad")
        result = q.run_next()
        self.assertFalse(result["success"])
        self.assertIn("permanent", result["error"])
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(runner.call_count, 3)

    def test_run_all_collects_results(self):
        runner = Mock(return_value={"task": "x", "success": True})
        q = SimpleJobQueue(runner=runner)
        q.enqueue("a")
        q.enqueue("b")
        results = q.run_all()
        self.assertEqual(len(results), 2)
        self.assertTrue(all(r["success"] for r in results))

    def test_summary_empty(self):
        runner = Mock()
        q = SimpleJobQueue(runner=runner)
        s = q.summary()
        self.assertEqual(s["total_jobs"], 0)
        self.assertEqual(s["succeeded"], 0)
        self.assertEqual(s["failed"], 0)
        self.assertEqual(s["success_rate"], 0.0)
        self.assertEqual(s["total_attempts"], 0)
        self.assertEqual(s["pending"], 0)
        self.assertIsNone(s["avg_duration_seconds"])

    def test_summary_mixed_results(self):
        runner = Mock(side_effect=[
            {"success": True, "attempts": 1, "duration_seconds": 1.2},
            RuntimeError("fail"),
            {"success": True, "duration_seconds": 0.8},
        ])
        q = SimpleJobQueue(runner=runner, max_retries=1)
        q.enqueue("good")
        q.enqueue("bad")
        q.enqueue("good2")
        q.run_all()
        s = q.summary()
        self.assertEqual(s["total_jobs"], 3)
        self.assertEqual(s["succeeded"], 2)
        self.assertEqual(s["failed"], 1)
        self.assertAlmostEqual(s["success_rate"], 0.667, places=2)
        self.assertGreaterEqual(s["total_attempts"], 4)  # 1 + 2 + 1
        self.assertEqual(s["pending"], 0)
        self.assertIsNotNone(s["avg_duration_seconds"])

    def test_failed_jobs_returns_only_failures(self):
        runner = Mock(side_effect=[
            {"success": True},
            RuntimeError("boom"),
            {"success": False, "error": "explicit"},
        ])
        q = SimpleJobQueue(runner=runner, max_retries=0)
        q.enqueue("ok")
        q.enqueue("fail1")
        q.enqueue("fail2")
        q.run_all()
        failed = q.failed_jobs()
        self.assertEqual(len(failed), 2)
        self.assertTrue(all(not r.get("success", True) for r in failed))

    def test_reenqueue_failed(self):
        runner = Mock(side_effect=[
            RuntimeError("fail1"),
            {"success": True, "task": "ok"},
        ])
        q = SimpleJobQueue(runner=runner, max_retries=0)
        q.enqueue("task1")
        q.enqueue("task2")
        q.run_all()
        self.assertEqual(len(q.failed_jobs()), 1)
        self.assertEqual(q.pending(), 0)
        count = q.reenqueue_failed()
        self.assertEqual(count, 1)
        self.assertEqual(q.pending(), 1)
        # Original failed result remains in history
        self.assertEqual(len(q.failed_jobs()), 1)
        self.assertEqual(q.queue[0], "task1")


if __name__ == "__main__":
    unittest.main()
