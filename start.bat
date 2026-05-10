@echo off
REM CronPilot - Quick Start Script for Windows
REM Usage: start.bat

echo CronPilot - AI-Powered Cron Job Scheduling Engine
echo ====================================================
echo.

REM Check Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Python is not installed. Please install Python 3.9+ first.
    exit /b 1
)

for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo Python %PYVER% detected

REM Set path and run
set PYTHONPATH=%PYTHONPATH%;%~dp0src
echo Starting CronPilot...
echo.
python "%~dp0cronpilot.py" %*
