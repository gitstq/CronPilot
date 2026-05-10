"""
CronPilot - Lightweight AI-Powered Cron Job Intelligent Scheduling Engine
轻量级AI驱动Cron任务智能调度引擎

Usage:
    cronpilot run                  Start the TUI dashboard and scheduler
    cronpilot add <expression> <command> [--name NAME] [--tag TAG]
    cronpilot ai <description>     Convert natural language to cron + create job
    cronpilot list                 List all scheduled jobs
    cronpilot remove <id>          Remove a job by ID
    cronpilot enable <id>          Enable a job
    cronpilot disable <id>         Disable a job
    cronpilot history [id]         Show execution history
    cronpilot export               Export jobs to JSON/YAML
    cronpilot import <file>        Import jobs from JSON/YAML
    cronpilot validate <expr>      Validate a cron expression
    cronpilot explain <expr>       Explain what a cron expression does
    cronpilot version              Show version info
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli import main

if __name__ == "__main__":
    main()
