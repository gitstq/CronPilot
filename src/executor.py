"""
Job executor module for CronPilot.
Handles the actual execution of cron jobs with timeout control,
output capture, and retry logic.
"""

import subprocess
import time
import threading
import os
import sys
import shlex
from datetime import datetime


class JobExecutor:
    """
    Executes cron jobs safely with timeout control, output capture,
    and automatic retry on failure.
    """

    def __init__(self, database, notifier=None):
        """
        Initialize the executor.

        Args:
            database: Database instance for logging
            notifier: Notifier instance for notifications
        """
        self.db = database
        self.notifier = notifier

    def execute_job(self, job, triggered_by="scheduler"):
        """
        Execute a single cron job.

        Args:
            job: Job dict from database
            triggered_by: How the execution was triggered

        Returns:
            dict: Execution result with success, output, error, duration_ms, exit_code
        """
        result = {
            "success": False,
            "output": "",
            "error": "",
            "exit_code": -1,
            "duration_ms": 0,
        }

        max_retries = job.get("retries", 0)
        timeout = job.get("timeout", 3600)
        command = job["command"]
        working_dir = job.get("working_dir") or None

        for attempt in range(max_retries + 1):
            start_time = time.time()

            try:
                # Execute the command
                proc = subprocess.Popen(
                    command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=working_dir,
                    text=True,
                    env=self._build_env()
                )

                try:
                    stdout, stderr = proc.communicate(timeout=timeout)
                    result["exit_code"] = proc.returncode
                    result["output"] = stdout
                    result["error"] = stderr
                    result["success"] = proc.returncode == 0

                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.communicate()  # Clean up
                    result["exit_code"] = -1
                    result["error"] = f"Job timed out after {timeout} seconds"
                    result["success"] = False

            except Exception as e:
                result["error"] = str(e)
                result["exit_code"] = -1
                result["success"] = False

            result["duration_ms"] = (time.time() - start_time) * 1000

            if result["success"]:
                break  # Success, no need to retry

            # If failed and retries remaining, wait before retry
            if attempt < max_retries:
                wait_time = min(2 ** attempt * 5, 60)  # Exponential backoff, max 60s
                time.sleep(wait_time)

        # Log the execution
        self.db.log_execution(
            job_id=job["id"],
            success=result["success"],
            output=result["output"],
            error=result["error"],
            exit_code=result["exit_code"],
            duration_ms=result["duration_ms"],
            triggered_by=triggered_by
        )

        # Send notification
        if self.notifier:
            if result["success"]:
                self.notifier.notify_success(job, result)
            else:
                self.notifier.notify_failure(job, result, attempt=max_retries)

        return result

    def _build_env(self):
        """Build environment variables for subprocess."""
        env = os.environ.copy()
        env["CRONPILOT"] = "1"
        env["CRONPILOT_JOB_ID"] = ""
        return env

    def dry_run(self, job):
        """
        Perform a dry run without actually executing the command.
        Returns what would happen.

        Args:
            job: Job dict

        Returns:
            dict: Dry run result
        """
        from cron_parser import CronParser

        next_runs = CronParser.get_next_run(job["expression"], n=3)
        return {
            "job_id": job["id"],
            "job_name": job.get("name", ""),
            "expression": job["expression"],
            "command": job["command"],
            "would_execute": True,
            "next_runs": [t.isoformat() for t in next_runs],
            "timeout": job.get("timeout", 3600),
            "retries": job.get("retries", 0),
            "working_dir": job.get("working_dir") or os.getcwd(),
        }
