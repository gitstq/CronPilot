"""
CLI entry point for CronPilot.
Handles command-line argument parsing and dispatches to appropriate handlers.
"""

import sys
import argparse
from cron_parser import CronScheduler
from database import Database
from ai_engine import AIEngine
from notifier import Notifier
from tui_dashboard import TUIDashboard
from utils import (
    print_success, print_error, print_info, print_warning,
    print_table, print_banner
)


def create_parser():
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="cronpilot",
        description="⚡ CronPilot - Lightweight AI-Powered Cron Job Intelligent Scheduling Engine",
        epilog="Examples:\n"
               "  cronpilot run                              # Start TUI dashboard\n"
               "  cronpilot add '*/5 * * * *' 'python script.py' --name 'My Task'\n"
               "  cronpilot ai 'Run backup every day at midnight'\n"
               "  cronpilot list                             # List all jobs\n"
               "  cronpilot validate '0 9 * * 1-5'          # Validate expression\n"
               "  cronpilot explain '*/15 9-17 * * MON-FRI' # Explain expression\n",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("-v", "--version", action="version",
                        version=f"CronPilot v1.0.0")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # run - Start TUI dashboard
    sub_run = subparsers.add_parser("run", help="Start TUI dashboard and scheduler")
    sub_run.add_argument("--no-tui", action="store_true",
                         help="Run scheduler without TUI (headless mode)")
    sub_run.add_argument("--port", type=int, default=0,
                         help="Web dashboard port (0 = disabled)")

    # add - Add a new cron job
    sub_add = subparsers.add_parser("add", help="Add a new cron job")
    sub_add.add_argument("expression", help="Cron expression (e.g., '*/5 * * * *')")
    sub_add.add_argument("command", help="Command to execute")
    sub_add.add_argument("--name", "-n", default=None, help="Job name")
    sub_add.add_argument("--tag", "-t", default=None, help="Job tag/category")
    sub_add.add_argument("--timeout", type=int, default=3600,
                         help="Execution timeout in seconds (default: 3600)")
    sub_add.add_argument("--retries", type=int, default=0,
                         help="Number of retries on failure (default: 0)")
    sub_add.add_argument("--depends", type=str, default=None,
                         help="Comma-separated job IDs this job depends on")
    sub_add.add_argument("--webhook", type=str, default=None,
                         help="Webhook URL for notifications")
    sub_add.add_argument("--working-dir", "-d", default=None,
                         help="Working directory for command execution")

    # ai - AI-powered job creation
    sub_ai = subparsers.add_parser("ai", help="Create job from natural language")
    sub_ai.add_argument("description", help="Natural language description of the schedule")
    sub_ai.add_argument("--exec", "-c", required=True, help="Command to execute")
    sub_ai.add_argument("--name", "-n", default=None, help="Job name")

    # list - List all jobs
    sub_list = subparsers.add_parser("list", help="List all scheduled jobs")
    sub_list.add_argument("--tag", "-t", default=None, help="Filter by tag")
    sub_list.add_argument("--status", "-s", choices=["enabled", "disabled", "all"],
                          default="all", help="Filter by status")

    # remove - Remove a job
    sub_rm = subparsers.add_parser("remove", help="Remove a job")
    sub_rm.add_argument("id", help="Job ID to remove")
    sub_rm.add_argument("--force", "-f", action="store_true",
                        help="Skip confirmation")

    # enable - Enable a job
    sub_en = subparsers.add_parser("enable", help="Enable a job")
    sub_en.add_argument("id", help="Job ID to enable")

    # disable - Disable a job
    sub_dis = subparsers.add_parser("disable", help="Disable a job")
    sub_dis.add_argument("id", help="Job ID to disable")

    # history - Show execution history
    sub_hist = subparsers.add_parser("history", help="Show execution history")
    sub_hist.add_argument("id", nargs="?", default=None, help="Job ID (optional)")
    sub_hist.add_argument("--limit", "-l", type=int, default=20,
                          help="Number of records to show")

    # export - Export jobs
    sub_export = subparsers.add_parser("export", help="Export jobs")
    sub_export.add_argument("--format", "-f", choices=["json", "yaml"],
                            default="json", help="Export format")
    sub_export.add_argument("--output", "-o", default=None,
                            help="Output file path (default: stdout)")

    # import - Import jobs
    sub_imp = subparsers.add_parser("import", help="Import jobs from file")
    sub_imp.add_argument("file", help="Input file path (JSON or YAML)")

    # validate - Validate cron expression
    sub_val = subparsers.add_parser("validate", help="Validate a cron expression")
    sub_val.add_argument("expression", help="Cron expression to validate")

    # explain - Explain cron expression
    sub_exp = subparsers.add_parser("explain", help="Explain a cron expression")
    sub_exp.add_argument("expression", help="Cron expression to explain")

    # test - Test run a job immediately
    sub_test = subparsers.add_parser("test", help="Test run a job immediately")
    sub_test.add_argument("id", help="Job ID to test run")

    # stats - Show statistics
    sub_stats = subparsers.add_parser("stats", help="Show job statistics")

    return parser


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    db = Database()
    ai = AIEngine()
    notifier = Notifier(db)

    try:
        if args.command == "run":
            _cmd_run(args, db, notifier)

        elif args.command == "add":
            _cmd_add(args, db, notifier)

        elif args.command == "ai":
            _cmd_ai(args, db, ai, notifier)

        elif args.command == "list":
            _cmd_list(args, db)

        elif args.command == "remove":
            _cmd_remove(args, db)

        elif args.command == "enable":
            _cmd_enable(args, db)

        elif args.command == "disable":
            _cmd_disable(args, db)

        elif args.command == "history":
            _cmd_history(args, db)

        elif args.command == "export":
            _cmd_export(args, db)

        elif args.command == "import":
            _cmd_import(args, db)

        elif args.command == "validate":
            _cmd_validate(args)

        elif args.command == "explain":
            _cmd_explain(args)

        elif args.command == "test":
            _cmd_test(args, db, notifier)

        elif args.command == "stats":
            _cmd_stats(args, db)

    except KeyboardInterrupt:
        print_info("\n👋 Operation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print_error(f"Error: {e}")
        sys.exit(1)


def _cmd_run(args, db, notifier):
    """Start the scheduler with optional TUI dashboard."""
    scheduler = CronScheduler(db, notifier)
    if args.no_tui:
        print_info("🚀 Starting CronPilot in headless mode...")
        scheduler.run_headless()
    else:
        dashboard = TUIDashboard(db, scheduler, notifier)
        dashboard.run()


def _cmd_add(args, db, notifier):
    """Add a new cron job."""
    from cron_parser import CronParser

    # Validate cron expression
    if not CronParser.validate(args.expression):
        print_error(f"Invalid cron expression: {args.expression}")
        sys.exit(1)

    depends = None
    if args.depends:
        depends = [d.strip() for d in args.depends.split(",")]

    job = db.add_job(
        expression=args.expression,
        command=args.command,
        name=args.name,
        tag=args.tag,
        timeout=args.timeout,
        retries=args.retries,
        depends_on=depends,
        webhook_url=args.webhook,
        working_dir=args.working_dir
    )

    if job:
        next_run = CronParser.get_next_run(args.expression, n=1)
        print_success(f"✅ Job added successfully!")
        print_info(f"   ID: {job['id']}")
        if job.get("name"):
            print_info(f"   Name: {job['name']}")
        print_info(f"   Expression: {args.expression}")
        print_info(f"   Command: {args.command}")
        if next_run:
            print_info(f"   Next run: {next_run[0].strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        print_error("Failed to add job.")
        sys.exit(1)


def _cmd_ai(args, db, ai, notifier):
    """Create a job from natural language description."""
    print_info("🤖 AI is analyzing your description...")
    result = ai.parse_natural_language(args.description)

    if not result:
        print_error("AI could not parse the description. Please try a more specific schedule.")
        sys.exit(1)

    print_success(f"AI Generated: {result['expression']}")
    print_info(f"Explanation: {result['explanation']}")

    job = db.add_job(
        expression=result["expression"],
        command=args.exec,
        name=args.name or result.get("suggested_name"),
        tag="ai-generated"
    )

    if job:
        print_success(f"✅ AI job created! ID: {job['id']}")
    else:
        print_error("Failed to create job.")
        sys.exit(1)


def _cmd_list(args, db):
    """List all scheduled jobs."""
    jobs = db.list_jobs(tag=args.tag, status=args.status)
    if not jobs:
        print_warning("No jobs found.")
        return

    headers = ["ID", "Name", "Expression", "Command", "Tag", "Status", "Next Run"]
    rows = []
    from cron_parser import CronParser
    for j in jobs:
        next_runs = CronParser.get_next_run(j["expression"], n=1)
        next_str = next_runs[0].strftime("%m-%d %H:%M") if next_runs else "N/A"
        rows.append([
            j["id"][:8],
            j.get("name", "-")[:20],
            j["expression"],
            j["command"][:30],
            j.get("tag", "-")[:10],
            "🟢" if j["enabled"] else "🔴",
            next_str
        ])

    print_table(headers, rows)


def _cmd_remove(args, db):
    """Remove a job by ID."""
    job = db.get_job(args.id)
    if not job:
        print_error(f"Job not found: {args.id}")
        sys.exit(1)

    if not args.force:
        confirm = input(f"Remove job '{job.get('name', args.id)}'? [y/N] ").strip().lower()
        if confirm != "y":
            print_info("Cancelled.")
            return

    if db.remove_job(args.id):
        print_success(f"✅ Job removed: {args.id}")
    else:
        print_error("Failed to remove job.")
        sys.exit(1)


def _cmd_enable(args, db):
    """Enable a job."""
    if db.toggle_job(args.id, enabled=True):
        print_success(f"✅ Job enabled: {args.id}")
    else:
        print_error(f"Job not found: {args.id}")
        sys.exit(1)


def _cmd_disable(args, db):
    """Disable a job."""
    if db.toggle_job(args.id, enabled=False):
        print_success(f"✅ Job disabled: {args.id}")
    else:
        print_error(f"Job not found: {args.id}")
        sys.exit(1)


def _cmd_history(args, db):
    """Show execution history."""
    records = db.get_history(job_id=args.id, limit=args.limit)
    if not records:
        print_warning("No execution history found.")
        return

    headers = ["Time", "Job", "Status", "Duration", "Exit Code"]
    rows = []
    for r in records:
        duration = f"{r['duration_ms']:.0f}ms" if r["duration_ms"] else "N/A"
        status = "✅" if r["success"] else "❌"
        rows.append([
            r["executed_at"][:19],
            r.get("job_name", r["job_id"])[:20],
            status,
            duration,
            str(r.get("exit_code", "-"))
        ])

    print_table(headers, rows)


def _cmd_export(args, db):
    """Export jobs to file."""
    import json
    jobs = db.list_jobs(status="all")
    data = {"version": "1.0", "jobs": jobs}

    if args.format == "json":
        content = json.dumps(data, indent=2, ensure_ascii=False, default=str)
    else:
        # Simple YAML export without pyyaml dependency
        lines = ["version: '1.0'", "jobs:"]
        for j in jobs:
            lines.append(f"  - id: \"{j['id']}\"")
            lines.append(f"    name: \"{j.get('name', '')}\"")
            lines.append(f"    expression: \"{j['expression']}\"")
            lines.append(f"    command: \"{j['command']}\"")
            lines.append(f"    tag: \"{j.get('tag', '')}\"")
            lines.append(f"    enabled: {str(j['enabled']).lower()}")
            lines.append(f"    timeout: {j.get('timeout', 3600)}")
            lines.append(f"    retries: {j.get('retries', 0)}")
        content = "\n".join(lines)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(content)
        print_success(f"✅ Exported {len(jobs)} jobs to {args.output}")
    else:
        print(content)


def _cmd_import(args, db):
    """Import jobs from file."""
    import json
    try:
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()

        if args.file.endswith(".yaml") or args.file.endswith(".yml"):
            # Simple YAML parsing without pyyaml
            jobs = _parse_simple_yaml(content)
        else:
            data = json.loads(content)
            jobs = data.get("jobs", [])

        count = 0
        for j in jobs:
            result = db.add_job(
                expression=j["expression"],
                command=j["command"],
                name=j.get("name"),
                tag=j.get("tag"),
                timeout=j.get("timeout", 3600),
                retries=j.get("retries", 0)
            )
            if result:
                count += 1

        print_success(f"✅ Imported {count}/{len(jobs)} jobs from {args.file}")

    except FileNotFoundError:
        print_error(f"File not found: {args.file}")
        sys.exit(1)
    except json.JSONDecodeError:
        print_error("Invalid JSON format.")
        sys.exit(1)


def _parse_simple_yaml(content):
    """Simple YAML parser for job import (no external dependency)."""
    jobs = []
    current = None
    for line in content.split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("- id:"):
            if current:
                jobs.append(current)
            current = {"id": line.split(":", 1)[1].strip().strip('"')}
        elif current and ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip().strip('"')
            if key == "enabled":
                val = val.lower() == "true"
            elif key in ("timeout", "retries"):
                val = int(val)
            current[key] = val
    if current:
        jobs.append(current)
    return jobs


def _cmd_validate(args):
    """Validate a cron expression."""
    from cron_parser import CronParser
    result = CronParser.validate(args.expression)
    if result:
        print_success(f"✅ Valid cron expression: {args.expression}")
        next_runs = CronParser.get_next_run(args.expression, n=5)
        if next_runs:
            print_info("Next 5 scheduled runs:")
            for i, t in enumerate(next_runs, 1):
                print_info(f"  {i}. {t.strftime('%Y-%m-%d %H:%M:%S')} ({t.strftime('%A')})")
    else:
        print_error(f"❌ Invalid cron expression: {args.expression}")
        sys.exit(1)


def _cmd_explain(args):
    """Explain what a cron expression does."""
    from cron_parser import CronParser
    explanation = CronParser.explain(args.expression)
    if explanation:
        print_success(f"Cron: {args.expression}")
        print_info(f"Meaning: {explanation}")
        next_runs = CronParser.get_next_run(args.expression, n=3)
        if next_runs:
            print_info("Next runs:")
            for t in next_runs:
                print_info(f"  📅 {t.strftime('%Y-%m-%d %H:%M:%S')} ({t.strftime('%A')})")
    else:
        print_error(f"Cannot explain: {args.expression}")
        sys.exit(1)


def _cmd_test(args, db, notifier):
    """Test run a job immediately."""
    job = db.get_job(args.id)
    if not job:
        print_error(f"Job not found: {args.id}")
        sys.exit(1)

    print_info(f"🧪 Test running job: {job.get('name', args.id)}")
    from executor import JobExecutor
    executor = JobExecutor(db, notifier)
    result = executor.execute_job(job)

    if result["success"]:
        print_success(f"✅ Test run successful!")
        print_info(f"   Duration: {result['duration_ms']:.0f}ms")
        if result.get("output"):
            print_info(f"   Output: {result['output'][:200]}")
    else:
        print_error(f"❌ Test run failed!")
        print_info(f"   Exit code: {result.get('exit_code', 'N/A')}")
        if result.get("error"):
            print_info(f"   Error: {result['error'][:200]}")


def _cmd_stats(args, db):
    """Show job execution statistics."""
    stats = db.get_stats()
    if not stats:
        print_warning("No statistics available yet.")
        return

    print_banner("📊 CronPilot Statistics")
    print_info(f"   Total Jobs: {stats.get('total_jobs', 0)}")
    print_info(f"   Enabled: {stats.get('enabled_jobs', 0)}")
    print_info(f"   Disabled: {stats.get('disabled_jobs', 0)}")
    print_info(f"   Total Executions: {stats.get('total_executions', 0)}")
    print_info(f"   Success Rate: {stats.get('success_rate', 0):.1f}%")
    print_info(f"   Avg Duration: {stats.get('avg_duration_ms', 0):.0f}ms")
    print_info(f"   Failed (24h): {stats.get('failed_24h', 0)}")
