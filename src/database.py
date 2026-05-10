"""
SQLite database layer for CronPilot.
Handles all data persistence for jobs, execution history, and configuration.
"""

import os
import json
import sqlite3
import uuid
from datetime import datetime, timedelta


class Database:
    """
    SQLite-based database for managing cron jobs, execution history,
    and system configuration. Zero external dependencies.
    """

    def __init__(self, db_path=None):
        """
        Initialize the database.

        Args:
            db_path: Path to SQLite database file. Defaults to ~/.cronpilot/jobs.db
        """
        if db_path is None:
            config_dir = os.path.expanduser("~/.cronpilot")
            os.makedirs(config_dir, exist_ok=True)
            db_path = os.path.join(config_dir, "jobs.db")

        self.db_path = db_path
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_tables()

    def _init_tables(self):
        """Create database tables if they don't exist."""
        cursor = self._conn.cursor()

        # Jobs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                name TEXT DEFAULT '',
                expression TEXT NOT NULL,
                command TEXT NOT NULL,
                tag TEXT DEFAULT '',
                enabled INTEGER DEFAULT 1,
                timeout INTEGER DEFAULT 3600,
                retries INTEGER DEFAULT 0,
                depends_on TEXT DEFAULT '[]',
                webhook_url TEXT DEFAULT '',
                working_dir TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_run_at TEXT,
                last_status TEXT,
                run_count INTEGER DEFAULT 0,
                success_count INTEGER DEFAULT 0,
                fail_count INTEGER DEFAULT 0
            )
        """)

        # Execution history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS execution_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT NOT NULL,
                job_name TEXT DEFAULT '',
                success INTEGER DEFAULT 0,
                exit_code INTEGER DEFAULT 0,
                output TEXT DEFAULT '',
                error TEXT DEFAULT '',
                duration_ms REAL DEFAULT 0,
                executed_at TEXT NOT NULL,
                triggered_by TEXT DEFAULT 'scheduler',
                FOREIGN KEY (job_id) REFERENCES jobs(id)
            )
        """)

        # System events log
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                message TEXT DEFAULT '',
                details TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)

        # Configuration table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_jobs_tag ON jobs(tag)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_jobs_enabled ON jobs(enabled)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_job ON execution_history(job_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_time ON execution_history(executed_at)")

        self._conn.commit()

    def add_job(self, expression, command, name=None, tag=None,
                timeout=3600, retries=0, depends_on=None,
                webhook_url=None, working_dir=None):
        """
        Add a new cron job.

        Args:
            expression: Cron expression
            command: Shell command to execute
            name: Optional job name
            tag: Optional tag/category
            timeout: Execution timeout in seconds
            retries: Number of retries on failure
            depends_on: List of job IDs this depends on
            webhook_url: Webhook URL for notifications
            working_dir: Working directory for command execution

        Returns:
            dict: Created job data, or None on failure
        """
        job_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        cursor = self._conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO jobs (id, name, expression, command, tag, enabled,
                                 timeout, retries, depends_on, webhook_url,
                                 working_dir, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job_id,
                name or "",
                expression,
                command,
                tag or "",
                timeout,
                retries,
                json.dumps(depends_on or []),
                webhook_url or "",
                working_dir or "",
                now,
                now
            ))
            self._conn.commit()
            return self.get_job(job_id)
        except Exception as e:
            self._conn.rollback()
            return None

    def get_job(self, job_id):
        """Get a job by ID. Returns dict or None."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
        row = cursor.fetchone()
        if row:
            job = dict(row)
            job["depends_on"] = json.loads(job.get("depends_on", "[]"))
            return job
        return None

    def list_jobs(self, tag=None, status="all"):
        """
        List all jobs with optional filtering.

        Args:
            tag: Filter by tag
            status: "enabled", "disabled", or "all"

        Returns:
            list: List of job dicts
        """
        cursor = self._conn.cursor()
        query = "SELECT * FROM jobs WHERE 1=1"
        params = []

        if tag:
            query += " AND tag = ?"
            params.append(tag)

        if status == "enabled":
            query += " AND enabled = 1"
        elif status == "disabled":
            query += " AND enabled = 0"

        query += " ORDER BY created_at DESC"

        cursor.execute(query, params)
        jobs = []
        for row in cursor.fetchall():
            job = dict(row)
            job["depends_on"] = json.loads(job.get("depends_on", "[]"))
            jobs.append(job)
        return jobs

    def remove_job(self, job_id):
        """Remove a job by ID. Returns True on success."""
        cursor = self._conn.cursor()
        try:
            cursor.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
            deleted = cursor.rowcount > 0
            cursor.execute("DELETE FROM execution_history WHERE job_id = ?", (job_id,))
            self._conn.commit()
            return deleted
        except Exception:
            self._conn.rollback()
            return False

    def toggle_job(self, job_id, enabled=True):
        """Enable or disable a job. Returns True on success."""
        cursor = self._conn.cursor()
        now = datetime.now().isoformat()
        try:
            cursor.execute(
                "UPDATE jobs SET enabled = ?, updated_at = ? WHERE id = ?",
                (1 if enabled else 0, now, job_id)
            )
            self._conn.commit()
            return cursor.rowcount > 0
        except Exception:
            self._conn.rollback()
            return False

    def update_job(self, job_id, **kwargs):
        """Update job fields. Returns True on success."""
        allowed = {"name", "expression", "command", "tag", "timeout",
                   "retries", "depends_on", "webhook_url", "working_dir"}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return False

        if "depends_on" in updates and isinstance(updates["depends_on"], list):
            updates["depends_on"] = json.dumps(updates["depends_on"])

        updates["updated_at"] = datetime.now().isoformat()
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [job_id]

        cursor = self._conn.cursor()
        try:
            cursor.execute(f"UPDATE jobs SET {set_clause} WHERE id = ?", values)
            self._conn.commit()
            return cursor.rowcount > 0
        except Exception:
            self._conn.rollback()
            return False

    def log_execution(self, job_id, success, output="", error="",
                      exit_code=0, duration_ms=0, triggered_by="scheduler"):
        """
        Log a job execution result.

        Args:
            job_id: Job ID
            success: Whether execution succeeded
            output: Command output
            error: Error message if failed
            exit_code: Process exit code
            duration_ms: Execution duration in milliseconds
            triggered_by: How the execution was triggered
        """
        job = self.get_job(job_id)
        job_name = job.get("name", "") if job else ""
        now = datetime.now().isoformat()

        cursor = self._conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO execution_history
                (job_id, job_name, success, exit_code, output, error,
                 duration_ms, executed_at, triggered_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (job_id, job_name, 1 if success else 0, exit_code,
                  output[:10000], error[:10000], duration_ms, now, triggered_by))

            # Update job stats
            status = "success" if success else "failed"
            cursor.execute("""
                UPDATE jobs SET
                    last_run_at = ?,
                    last_status = ?,
                    run_count = run_count + 1,
                    success_count = success_count + ?,
                    fail_count = fail_count + ?,
                    updated_at = ?
                WHERE id = ?
            """, (now, status, 1 if success else 0,
                  0 if success else 1, now, job_id))

            self._conn.commit()
        except Exception:
            self._conn.rollback()

    def get_history(self, job_id=None, limit=20, since=None):
        """
        Get execution history.

        Args:
            job_id: Filter by job ID (None for all)
            limit: Max records to return
            since: Only return records after this datetime

        Returns:
            list: List of execution records
        """
        cursor = self._conn.cursor()
        query = "SELECT * FROM execution_history WHERE 1=1"
        params = []

        if job_id:
            query += " AND job_id = ?"
            params.append(job_id)

        if since:
            query += " AND executed_at > ?"
            params.append(since.isoformat())

        query += " ORDER BY executed_at DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def get_stats(self):
        """Get overall execution statistics."""
        cursor = self._conn.cursor()

        # Job counts
        cursor.execute("SELECT COUNT(*) as total FROM jobs")
        total_jobs = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as count FROM jobs WHERE enabled = 1")
        enabled_jobs = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) as count FROM jobs WHERE enabled = 0")
        disabled_jobs = cursor.fetchone()["count"]

        # Execution stats
        cursor.execute("SELECT COUNT(*) as total FROM execution_history")
        total_executions = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successes,
                AVG(duration_ms) as avg_duration
            FROM execution_history
        """)
        row = cursor.fetchone()
        success_rate = (row["successes"] / row["total"] * 100) if row["total"] > 0 else 0
        avg_duration = row["avg_duration"] or 0

        # Failed in last 24h
        since = (datetime.now() - timedelta(hours=24)).isoformat()
        cursor.execute("""
            SELECT COUNT(*) as count FROM execution_history
            WHERE success = 0 AND executed_at > ?
        """, (since,))
        failed_24h = cursor.fetchone()["count"]

        return {
            "total_jobs": total_jobs,
            "enabled_jobs": enabled_jobs,
            "disabled_jobs": disabled_jobs,
            "total_executions": total_executions,
            "success_rate": success_rate,
            "avg_duration_ms": avg_duration,
            "failed_24h": failed_24h,
        }

    def log_system_event(self, event_type, message, details=None):
        """Log a system event."""
        cursor = self._conn.cursor()
        now = datetime.now().isoformat()
        try:
            cursor.execute("""
                INSERT INTO system_events (event_type, message, details, created_at)
                VALUES (?, ?, ?, ?)
            """, (event_type, message, json.dumps(details or {}), now))
            self._conn.commit()
        except Exception:
            pass

    def get_config(self, key, default=None):
        """Get a configuration value."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT value FROM config WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row["value"] if row else default

    def set_config(self, key, value):
        """Set a configuration value."""
        cursor = self._conn.cursor()
        now = datetime.now().isoformat()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO config (key, value, updated_at)
                VALUES (?, ?, ?)
            """, (key, str(value), now))
            self._conn.commit()
        except Exception:
            self._conn.rollback()

    def close(self):
        """Close the database connection."""
        self._conn.close()
