#!/usr/bin/env python3
"""Unit tests for the orchestrator job queue (retry + success flags)."""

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


if __name__ == "__main__":
    unittest.main()
