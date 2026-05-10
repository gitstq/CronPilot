"""
TUI Dashboard for CronPilot.
Provides a real-time terminal dashboard for monitoring cron jobs.
"""

import time
import os
import sys
from datetime import datetime, timedelta


class TUIDashboard:
    """
    Terminal-based dashboard for monitoring and managing cron jobs.
    Uses ANSI escape codes for a rich terminal UI experience.
    """

    # ANSI color codes
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_BLUE = "\033[44m"
    BG_GREEN = "\033[42m"
    BG_RED = "\033[41m"

    def __init__(self, database, scheduler, notifier):
        """
        Initialize the TUI dashboard.

        Args:
            database: Database instance
            scheduler: CronScheduler instance
            notifier: Notifier instance
        """
        self.db = database
        self.scheduler = scheduler
        self.notifier = notifier
        self._running = False
        self._selected_index = 0
        self._current_view = "jobs"  # jobs, history, stats

    def run(self):
        """Run the TUI dashboard (main loop)."""
        # Check terminal capabilities
        if not self._supports_ansi():
            print_info("⚠️  Terminal does not support ANSI colors. Running in headless mode.")
            self.scheduler.run_headless()
            return

        self._running = True
        self.scheduler.start()

        # Clear screen and show banner
        self._clear_screen()
        self._show_banner()

        try:
            while self._running:
                self._render_dashboard()
                self._handle_input(timeout=2)
        except KeyboardInterrupt:
            pass
        finally:
            self.scheduler.stop()
            self._clear_screen()
            print_info("👋 CronPilot stopped. Goodbye!")

    def _supports_ansi(self):
        """Check if the terminal supports ANSI escape codes."""
        if os.name == "nt":
            return os.environ.get("ANSICON") or os.environ.get("WT_SESSION")
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

    def _clear_screen(self):
        """Clear the terminal screen."""
        print("\033[2J\033[H", end="")

    def _move_cursor(self, row, col):
        """Move cursor to position."""
        print(f"\033[{row};{col}H", end="")

    def _show_banner(self):
        """Show the CronPilot banner."""
        banner = f"""
{self.CYAN}{self.BOLD}╔══════════════════════════════════════════════════════╗
║  ⚡ CronPilot - AI Cron Job Scheduling Engine      ║
║  Lightweight · Zero Dependencies · Cross-Platform   ║
╚══════════════════════════════════════════════════════╝{self.RESET}
"""
        print(banner)

    def _render_dashboard(self):
        """Render the main dashboard view."""
        self._clear_screen()

        # Header
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        stats = self.db.get_stats()

        header = (
            f"{self.BG_BLUE}{self.WHITE}{self.BOLD}"
            f"  ⚡ CronPilot Dashboard  "
            f"{self.RESET}"
            f"  {self.DIM}{now}{self.RESET}"
            f"  "
            f"{self.GREEN}● {stats.get('enabled_jobs', 0)} active{self.RESET}"
            f"  "
            f"{self.RED}● {stats.get('failed_24h', 0)} failed(24h){self.RESET}"
        )
        print(header)
        print(f"{self.DIM}{'─' * 60}{self.RESET}")

        # View tabs
        tabs = [
            ("📋 Jobs", "jobs"),
            ("📜 History", "history"),
            ("📊 Stats", "stats"),
        ]
        tab_line = "  "
        for label, key in tabs:
            if self._current_view == key:
                tab_line += f"{self.BOLD}{self.CYAN}[{label}]{self.RESET}  "
            else:
                tab_line += f"{self.DIM}{label}{self.RESET}  "
        print(tab_line)
        print(f"{self.DIM}{'─' * 60}{self.RESET}")

        # Render current view
        if self._current_view == "jobs":
            self._render_jobs_view()
        elif self._current_view == "history":
            self._render_history_view()
        elif self._current_view == "stats":
            self._render_stats_view(stats)

        # Footer
        print(f"\n{self.DIM}{'─' * 60}{self.RESET}")
        footer = (
            f"  {self.DIM}[Tab] Switch view  [↑↓] Navigate  "
            f"[Enter] Details  [e] Enable  [d] Disable  "
            f"[t] Test  [q] Quit{self.RESET}"
        )
        print(footer)

    def _render_jobs_view(self):
        """Render the jobs list view."""
        jobs = self.db.list_jobs(status="all")

        if not jobs:
            print(f"\n  {self.YELLOW}No jobs configured yet.{self.RESET}")
            print(f"  {self.DIM}Use 'cronpilot add' or 'cronpilot ai' to create jobs.{self.RESET}")
            return

        from cron_parser import CronParser

        # Table header
        header = (
            f"  {self.BOLD}{'#':<4} {'Status':<6} {'Name':<20} "
            f"{'Expression':<18} {'Command':<25} {'Next':<16}{self.RESET}"
        )
        print(header)
        print(f"  {self.DIM}{'─' * 95}{self.RESET}")

        for i, job in enumerate(jobs):
            # Highlight selected row
            prefix = f"  {self.BOLD}{self.CYAN}→{self.RESET} " if i == self._selected_index else "    "

            # Status indicator
            status = f"{self.GREEN}● ON{self.RESET}" if job["enabled"] else f"{self.RED}● OFF{self.RESET}"

            # Name
            name = job.get("name", "-")[:18]

            # Expression
            expr = job["expression"]

            # Command
            cmd = job["command"][:23]

            # Next run
            next_runs = CronParser.get_next_run(job["expression"], n=1)
            if next_runs:
                next_str = next_runs[0].strftime("%m-%d %H:%M")
            else:
                next_str = "N/A"

            # Last status
            last = job.get("last_status", "")
            if last == "success":
                name = f"{self.GREEN}{name}{self.RESET}"
            elif last == "failed":
                name = f"{self.RED}{name}{self.RESET}"

            row = f"{prefix}{status}  {name:<20} {expr:<18} {cmd:<25} {next_str:<16}"
            print(row)

        # Summary
        print(f"\n  {self.DIM}Total: {len(jobs)} jobs | "
              f"Enabled: {sum(1 for j in jobs if j['enabled'])} | "
              f"Disabled: {sum(1 for j in jobs if not j['enabled'])}{self.RESET}")

    def _render_history_view(self):
        """Render the execution history view."""
        records = self.db.get_history(limit=15)

        if not records:
            print(f"\n  {self.YELLOW}No execution history yet.{self.RESET}")
            return

        header = (
            f"  {self.BOLD}{'Time':<20} {'Job':<20} "
            f"{'Status':<8} {'Duration':<10} {'Exit':<6}{self.RESET}"
        )
        print(header)
        print(f"  {self.DIM}{'─' * 70}{self.RESET}")

        for r in records:
            time_str = r["executed_at"][:19]
            name = r.get("job_name", r["job_id"][:8])[:18]
            status = f"{self.GREEN}✅ OK{self.RESET}" if r["success"] else f"{self.RED}❌ FAIL{self.RESET}"
            duration = f"{r['duration_ms']:.0f}ms" if r["duration_ms"] else "N/A"
            exit_code = str(r.get("exit_code", "-"))

            print(f"  {time_str}  {name:<20} {status:<14} {duration:<10} {exit_code:<6}")

    def _render_stats_view(self, stats):
        """Render the statistics view."""
        print(f"\n  {self.BOLD}{self.CYAN}📊 Execution Statistics{self.RESET}\n")

        # Success rate bar
        rate = stats.get("success_rate", 0)
        bar_len = 40
        filled = int(bar_len * rate / 100)
        bar = f"{self.GREEN}{'█' * filled}{self.RESET}{self.DIM}{'░' * (bar_len - filled)}{self.RESET}"

        print(f"  Success Rate: {bar} {rate:.1f}%")
        print()

        # Stats grid
        items = [
            ("📋 Total Jobs", str(stats.get("total_jobs", 0))),
            ("🟢 Enabled", str(stats.get("enabled_jobs", 0))),
            ("🔴 Disabled", str(stats.get("disabled_jobs", 0))),
            ("▶️ Total Executions", str(stats.get("total_executions", 0))),
            ("⏱️ Avg Duration", f"{stats.get('avg_duration_ms', 0):.0f}ms"),
            ("❌ Failed (24h)", str(stats.get("failed_24h", 0))),
        ]

        for i, (label, value) in enumerate(items):
            col = i % 3
            if col == 0 and i > 0:
                print()
            print(f"  {self.BOLD}{label:<22}{self.RESET} {self.CYAN}{value}{self.RESET}", end="  ")

        print()

        # Recent failures
        failed = self.db.get_history(limit=5)
        failed = [r for r in failed if not r["success"]]

        if failed:
            print(f"\n  {self.RED}{self.BOLD}⚠️ Recent Failures:{self.RESET}")
            for r in failed:
                name = r.get("job_name", r["job_id"][:8])
                error = (r.get("error") or "Unknown error")[:50]
                print(f"  {self.DIM}{r['executed_at'][:16]}{self.RESET} {self.RED}{name}{self.RESET}: {error}")

    def _handle_input(self, timeout=2):
        """
        Handle keyboard input with timeout.

        Args:
            timeout: Seconds to wait for input
        """
        import select

        # Check if stdin has data available (non-blocking)
        if os.name != "nt":
            try:
                dr, _, _ = select.select([sys.stdin], [], [], timeout)
                if not dr:
                    return

                key = sys.stdin.read(1)

                if key == "q":
                    self._running = False
                elif key == "\t":
                    views = ["jobs", "history", "stats"]
                    idx = views.index(self._current_view)
                    self._current_view = views[(idx + 1) % len(views)]
                elif key == "\033":  # Arrow key
                    sys.stdin.read(1)  # skip '['
                    arrow = sys.stdin.read(1)
                    jobs = self.db.list_jobs(status="all")
                    if arrow == "A" and self._selected_index > 0:
                        self._selected_index -= 1
                    elif arrow == "B" and self._selected_index < len(jobs) - 1:
                        self._selected_index += 1
                elif key == "e":
                    self._toggle_selected_job(True)
                elif key == "d":
                    self._toggle_selected_job(False)
                elif key == "t":
                    self._test_selected_job()
                elif key == "r":
                    self._render_dashboard()

            except (ImportError, ValueError, IOError):
                time.sleep(timeout)
        else:
            time.sleep(timeout)

    def _toggle_selected_job(self, enable):
        """Enable or disable the selected job."""
        jobs = self.db.list_jobs(status="all")
        if 0 <= self._selected_index < len(jobs):
            job = jobs[self._selected_index]
            self.db.toggle_job(job["id"], enabled=enable)

    def _test_selected_job(self):
        """Test run the selected job."""
        jobs = self.db.list_jobs(status="all")
        if 0 <= self._selected_index < len(jobs):
            job = jobs[self._selected_index]
            from executor import JobExecutor
            executor = JobExecutor(self.db, self.notifier)
            threading.Thread(
                target=executor.execute_job,
                args=(job, "manual"),
                daemon=True
            ).start()
