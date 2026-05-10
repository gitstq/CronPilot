"""
Cron expression parser and scheduler.
Supports standard 5-field cron expressions with extended features.
"""

import re
import time
import threading
from datetime import datetime, timedelta
from collections import defaultdict


# Month and weekday name mappings
MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
}
WEEKDAYS = {
    "sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6
}


class CronParser:
    """
    Parses and evaluates standard 5-field cron expressions.
    Format: minute hour day_of_month month day_of_week
    """

    FIELD_RANGES = [
        (0, 59),   # minute
        (0, 23),   # hour
        (1, 31),   # day of month
        (1, 12),   # month
        (0, 6),    # day of week (0=Sunday)
    ]

    FIELD_NAMES = ["minute", "hour", "day", "month", "weekday"]

    @staticmethod
    def validate(expression):
        """Validate a cron expression. Returns True if valid."""
        try:
            CronParser._parse_fields(expression)
            return True
        except (ValueError, IndexError):
            return False

    @staticmethod
    def _parse_fields(expression):
        """Parse cron expression into field values."""
        fields = expression.strip().split()
        if len(fields) != 5:
            raise ValueError(f"Expected 5 fields, got {len(fields)}")

        parsed = []
        for i, field in enumerate(fields):
            values = CronParser._parse_field(field, i)
            parsed.append(values)
        return parsed

    @staticmethod
    def _parse_field(field, field_index):
        """Parse a single cron field into a set of valid values."""
        min_val, max_val = CronParser.FIELD_RANGES[field_index]

        # Replace named values
        if field_index == 3:  # month
            for name, num in MONTHS.items():
                field = re.sub(rf'\b{name}\b', str(num), field, flags=re.IGNORECASE)
        elif field_index == 4:  # weekday
            for name, num in WEEKDAYS.items():
                field = re.sub(rf'\b{name}\b', str(num), field, flags=re.IGNORECASE)

        values = set()

        for part in field.split(","):
            if "/" in part:
                # Range with step: */5, 1-30/2
                range_part, step_str = part.split("/", 1)
                step = int(step_str)
                if range_part == "*":
                    start, end = min_val, max_val
                elif "-" in range_part:
                    start, end = map(int, range_part.split("-", 1))
                else:
                    start = int(range_part)
                    end = max_val
                values.update(range(start, end + 1, step))
            elif "-" in part:
                # Range: 1-5
                start, end = map(int, part.split("-", 1))
                values.update(range(start, end + 1))
            elif part == "*":
                # Wildcard: all values
                values.update(range(min_val, max_val + 1))
            else:
                # Single value
                val = int(part)
                if val < min_val or val > max_val:
                    raise ValueError(f"Value {val} out of range [{min_val}-{max_val}]")
                values.add(val)

        return values

    @staticmethod
    def matches(expression, dt=None):
        """Check if a datetime matches the cron expression."""
        if dt is None:
            dt = datetime.now()

        fields = CronParser._parse_fields(expression)

        # Convert Python weekday (0=Monday) to cron weekday (0=Sunday)
        cron_weekday = (dt.weekday() + 1) % 7

        checks = [
            dt.minute in fields[0],
            dt.hour in fields[1],
            dt.day in fields[2],
            dt.month in fields[3],
            cron_weekday in fields[4],
        ]

        return all(checks)

    @staticmethod
    def get_next_run(expression, n=1, base_time=None):
        """
        Calculate the next n run times for a cron expression.
        Returns a list of datetime objects.
        """
        if base_time is None:
            base_time = datetime.now()

        fields = CronParser._parse_fields(expression)
        results = []
        current = base_time.replace(second=0, microsecond=0) + timedelta(minutes=1)
        max_iterations = 525960  # 1 year of minutes

        while len(results) < n and max_iterations > 0:
            max_iterations -= 1

            cron_weekday = (current.weekday() + 1) % 7

            if (current.minute in fields[0] and
                current.hour in fields[1] and
                current.day in fields[2] and
                current.month in fields[3] and
                cron_weekday in fields[4]):
                results.append(current)

            current += timedelta(minutes=1)

        return results

    @staticmethod
    def explain(expression):
        """
        Generate a human-readable explanation of a cron expression.
        Returns a string description.
        """
        try:
            fields = CronParser._parse_fields(expression)
        except (ValueError, IndexError):
            return None

        parts = []

        # Minute
        minute_vals = sorted(fields[0])
        if minute_vals == list(range(0, 60)):
            parts.append("Every minute")
        elif len(minute_vals) == 1:
            parts.append(f"At minute {minute_vals[0]}")
        elif all(minute_vals[i] - minute_vals[i-1] == minute_vals[1] - minute_vals[0]
                 for i in range(2, len(minute_vals))):
            step = minute_vals[1] - minute_vals[0]
            parts.append(f"Every {step} minutes")
        else:
            parts.append(f"At minutes {', '.join(map(str, minute_vals))}")

        # Hour
        hour_vals = sorted(fields[1])
        if hour_vals == list(range(0, 24)):
            parts.append("every hour")
        elif len(hour_vals) == 1:
            parts.append(f"past hour {hour_vals[0]:02d}")
        elif len(hour_vals) == 2 and hour_vals[1] - hour_vals[0] == 12:
            parts.append("twice daily")
        else:
            parts.append(f"past hours {', '.join(f'{h:02d}' for h in hour_vals)}")

        # Day of month
        dom_vals = sorted(fields[2])
        if dom_vals != list(range(1, 32)):
            if len(dom_vals) == 1:
                parts.append(f"on day {dom_vals[0]} of the month")
            else:
                parts.append(f"on days {', '.join(map(str, dom_vals))} of the month")

        # Month
        month_vals = sorted(fields[3])
        if month_vals != list(range(1, 13)):
            month_names = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            names = [month_names[m] for m in month_vals]
            parts.append(f"in {', '.join(names)}")

        # Day of week
        dow_vals = sorted(fields[4])
        if dow_vals != list(range(0, 7)):
            dow_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
            names = [dow_names[d] for d in dow_vals]
            parts.append(f"on {', '.join(names)}")

        return " ".join(parts) + "."


class CronScheduler:
    """
    Main scheduler that manages cron job execution.
    Runs in a background thread and triggers jobs at their scheduled times.
    """

    def __init__(self, database, notifier=None, tick_interval=30):
        """
        Initialize the scheduler.

        Args:
            database: Database instance for job storage
            notifier: Notifier instance for notifications
            tick_interval: Seconds between scheduler ticks (default: 30)
        """
        self.db = database
        self.notifier = notifier
        self.tick_interval = tick_interval
        self._running = False
        self._thread = None
        self._lock = threading.Lock()
        self._last_tick = None
        self._executed_in_tick = set()  # Track executed jobs per tick

    def start(self):
        """Start the scheduler in a background thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the scheduler."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)

    def _run_loop(self):
        """Main scheduler loop."""
        while self._running:
            try:
                now = datetime.now()
                current_minute = now.replace(second=0, microsecond=0)

                # Only process each minute once
                if self._last_tick != current_minute:
                    self._last_tick = current_minute
                    self._executed_in_tick.clear()
                    self._check_jobs(current_minute)

                time.sleep(self.tick_interval)

            except Exception as e:
                # Log but don't crash the scheduler
                try:
                    self.db.log_system_event("scheduler_error", str(e))
                except Exception:
                    pass
                time.sleep(self.tick_interval)

    def _check_jobs(self, dt):
        """Check and execute all jobs that should run at the given time."""
        jobs = self.db.list_jobs(status="enabled")
        from executor import JobExecutor

        executor = JobExecutor(self.db, self.notifier)

        for job in jobs:
            if job["id"] in self._executed_in_tick:
                continue

            try:
                if CronParser.matches(job["expression"], dt):
                    # Check dependencies
                    if not self._check_dependencies(job):
                        self.db.log_execution(
                            job_id=job["id"],
                            success=False,
                            error="Dependency not satisfied",
                            exit_code=-1
                        )
                        continue

                    self._executed_in_tick.add(job["id"])
                    # Execute in a separate thread to not block the scheduler
                    threading.Thread(
                        target=executor.execute_job,
                        args=(job,),
                        daemon=True
                    ).start()

            except Exception as e:
                self.db.log_execution(
                    job_id=job["id"],
                    success=False,
                    error=str(e),
                    exit_code=-1
                )

    def _check_dependencies(self, job):
        """Check if all dependencies of a job have completed successfully."""
        depends_on = job.get("depends_on") or []
        if not depends_on:
            return True

        for dep_id in depends_on:
            dep_job = self.db.get_job(dep_id)
            if not dep_job:
                return False
            # Check last execution was successful
            history = self.db.get_history(job_id=dep_id, limit=1)
            if not history or not history[0]["success"]:
                return False

        return True

    def run_headless(self):
        """Run the scheduler in headless mode (blocking)."""
        print_info("🚀 CronPilot scheduler started (headless mode)")
        print_info("Press Ctrl+C to stop.\n")

        jobs = self.db.list_jobs(status="enabled")
        if not jobs:
            print_warning("No enabled jobs found. Add jobs with 'cronpilot add' or 'cronpilot ai'.")
        else:
            print_info(f"Loaded {len(jobs)} enabled job(s):")
            from cron_parser import CronParser
            for j in jobs:
                next_runs = CronParser.get_next_run(j["expression"], n=1)
                next_str = next_runs[0].strftime("%Y-%m-%d %H:%M:%S") if next_runs else "N/A"
                name = j.get("name", j["id"][:8])
                print_info(f"  📌 {name}: {j['expression']} → {j['command'][:40]}")
                print_info(f"     Next: {next_str}")
            print()

        self._running = True
        try:
            while self._running:
                now = datetime.now()
                current_minute = now.replace(second=0, microsecond=0)
                if self._last_tick != current_minute:
                    self._last_tick = current_minute
                    self._executed_in_tick.clear()
                    self._check_jobs(current_minute)
                time.sleep(self.tick_interval)
        except KeyboardInterrupt:
            self._running = False
            print_info("\n👋 Scheduler stopped.")
