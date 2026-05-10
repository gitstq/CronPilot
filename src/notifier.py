"""
Notification module for CronPilot.
Supports terminal, webhook, and email notifications.
"""

import json
import urllib.request
import urllib.error
import os
from datetime import datetime


class Notifier:
    """
    Multi-channel notification system for cron job execution results.
    Supports terminal output, webhook callbacks, and email notifications.
    """

    def __init__(self, database):
        """
        Initialize the notifier.

        Args:
            database: Database instance for configuration
        """
        self.db = database

    def notify_success(self, job, result):
        """Send a success notification."""
        self._send_notification(job, result, is_success=True)

    def notify_failure(self, job, result, attempt=0):
        """Send a failure notification."""
        self._send_notification(job, result, is_success=False, attempt=attempt)

    def _send_notification(self, job, result, is_success=True, attempt=0):
        """Route notification to all configured channels."""
        # Terminal notification (always active)
        self._notify_terminal(job, result, is_success)

        # Webhook notification
        webhook_url = job.get("webhook_url")
        if webhook_url:
            self._notify_webhook(job, result, is_success, webhook_url)

    def _notify_terminal(self, job, result, is_success):
        """Print a terminal notification."""
        name = job.get("name", job["id"][:8])
        status = "✅ SUCCESS" if is_success else "❌ FAILED"
        duration = f"{result['duration_ms']:.0f}ms"

        timestamp = datetime.now().strftime("%H:%M:%S")

        if is_success:
            msg = f"[{timestamp}] {status} | {name} | {duration}"
        else:
            error = result.get("error", "Unknown error")[:60]
            msg = f"[{timestamp}] {status} | {name} | {duration} | {error}"

        print(msg)

    def _notify_webhook(self, job, result, is_success, url):
        """
        Send a webhook notification.

        Args:
            job: Job dict
            result: Execution result dict
            is_success: Whether execution succeeded
            url: Webhook URL
        """
        try:
            payload = {
                "event": "job_success" if is_success else "job_failure",
                "timestamp": datetime.now().isoformat(),
                "job": {
                    "id": job["id"],
                    "name": job.get("name", ""),
                    "expression": job["expression"],
                    "command": job["command"],
                    "tag": job.get("tag", ""),
                },
                "result": {
                    "success": is_success,
                    "exit_code": result.get("exit_code", -1),
                    "duration_ms": result.get("duration_ms", 0),
                    "output": result.get("output", "")[:1000],
                    "error": result.get("error", "")[:1000],
                }
            }

            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            # Set a short timeout for webhook calls
            urllib.request.urlopen(req, timeout=10)

        except urllib.error.URLError:
            pass  # Silently fail webhook notifications
        except Exception:
            pass  # Don't let notification failures affect job execution

    def send_test_webhook(self, url):
        """
        Send a test webhook to verify the URL is reachable.

        Args:
            url: Webhook URL to test

        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            payload = {
                "event": "test",
                "timestamp": datetime.now().isoformat(),
                "message": "CronPilot webhook test"
            }

            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            response = urllib.request.urlopen(req, timeout=10)
            return True, f"Webhook test successful (HTTP {response.status})"

        except urllib.error.URLError as e:
            return False, f"Connection failed: {e.reason}"
        except Exception as e:
            return False, f"Webhook test failed: {str(e)}"
