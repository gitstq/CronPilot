"""
Tests for CronPilot - Database Module
"""

import sys
import os
import unittest
import tempfile
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from database import Database


class TestDatabase(unittest.TestCase):
    """Test database operations."""

    def setUp(self):
        """Create a temporary database for testing."""
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.db = Database(self.db_path)

    def tearDown(self):
        """Clean up temporary database."""
        self.db.close()
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def test_add_job(self):
        job = self.db.add_job(
            expression="*/5 * * * *",
            command="echo hello"
        )
        self.assertIsNotNone(job)
        self.assertEqual(job["expression"], "*/5 * * * *")
        self.assertEqual(job["command"], "echo hello")
        self.assertTrue(job["enabled"])

    def test_add_job_with_options(self):
        job = self.db.add_job(
            expression="0 9 * * *",
            command="python script.py",
            name="Daily Report",
            tag="reports",
            timeout=1800,
            retries=3
        )
        self.assertIsNotNone(job)
        self.assertEqual(job["name"], "Daily Report")
        self.assertEqual(job["tag"], "reports")
        self.assertEqual(job["timeout"], 1800)
        self.assertEqual(job["retries"], 3)

    def test_get_job(self):
        job = self.db.add_job(
            expression="* * * * *",
            command="ls"
        )
        fetched = self.db.get_job(job["id"])
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched["id"], job["id"])

    def test_get_nonexistent_job(self):
        fetched = self.db.get_job("nonexistent-id")
        self.assertIsNone(fetched)

    def test_list_jobs(self):
        self.db.add_job(expression="* * * * *", command="cmd1")
        self.db.add_job(expression="*/5 * * * *", command="cmd2")
        jobs = self.db.list_jobs()
        self.assertEqual(len(jobs), 2)

    def test_list_jobs_filter_by_tag(self):
        self.db.add_job(expression="* * * * *", command="cmd1", tag="test")
        self.db.add_job(expression="*/5 * * * *", command="cmd2", tag="prod")
        jobs = self.db.list_jobs(tag="test")
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["tag"], "test")

    def test_remove_job(self):
        job = self.db.add_job(expression="* * * * *", command="cmd")
        result = self.db.remove_job(job["id"])
        self.assertTrue(result)
        fetched = self.db.get_job(job["id"])
        self.assertIsNone(fetched)

    def test_toggle_job(self):
        job = self.db.add_job(expression="* * * * *", command="cmd")
        self.db.toggle_job(job["id"], enabled=False)
        fetched = self.db.get_job(job["id"])
        self.assertFalse(fetched["enabled"])

    def test_log_execution(self):
        job = self.db.add_job(expression="* * * * *", command="cmd")
        self.db.log_execution(
            job_id=job["id"],
            success=True,
            output="hello world",
            duration_ms=150.5
        )
        history = self.db.get_history(job_id=job["id"])
        self.assertEqual(len(history), 1)
        self.assertTrue(history[0]["success"])
        self.assertEqual(history[0]["output"], "hello world")

    def test_get_stats(self):
        job = self.db.add_job(expression="* * * * *", command="cmd")
        self.db.log_execution(job_id=job["id"], success=True, duration_ms=100)
        self.db.log_execution(job_id=job["id"], success=True, duration_ms=200)
        self.db.log_execution(job_id=job["id"], success=False, duration_ms=50)

        stats = self.db.get_stats()
        self.assertEqual(stats["total_jobs"], 1)
        self.assertEqual(stats["enabled_jobs"], 1)
        self.assertEqual(stats["total_executions"], 3)
        self.assertAlmostEqual(stats["success_rate"], 66.67, places=1)

    def test_config(self):
        self.db.set_config("test_key", "test_value")
        value = self.db.get_config("test_key")
        self.assertEqual(value, "test_value")

        default = self.db.get_config("nonexistent", "default")
        self.assertEqual(default, "default")

    def test_dependencies(self):
        job1 = self.db.add_job(expression="* * * * *", command="cmd1")
        job2 = self.db.add_job(
            expression="*/5 * * * *",
            command="cmd2",
            depends_on=[job1["id"]]
        )
        fetched = self.db.get_job(job2["id"])
        self.assertEqual(len(fetched["depends_on"]), 1)
        self.assertEqual(fetched["depends_on"][0], job1["id"])


if __name__ == "__main__":
    unittest.main()
