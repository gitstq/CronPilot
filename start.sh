#!/bin/bash
# CronPilot - Quick Start Script
# Usage: chmod +x start.sh && ./start.sh

set -e

echo "⚡ CronPilot - AI-Powered Cron Job Scheduling Engine"
echo "===================================================="
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9+ first."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✅ Python $PYTHON_VERSION detected"

# Ensure src is in path
export PYTHONPATH="${PYTHONPATH}:$(dirname "$0")/src"

# Run CronPilot
echo "🚀 Starting CronPilot..."
echo ""
python3 "$(dirname "$0")/cronpilot.py" "$@"
