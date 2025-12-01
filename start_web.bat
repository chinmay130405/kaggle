@echo off
title HOMSA Web Interface

echo.
echo ========================================
echo   HOMSA Web Interface Launcher
echo ========================================
echo.

cd /d "%~dp0"

echo Installing/updating dependencies...
pip install -r web\requirements.txt

echo.
echo Starting HOMSA Web Interface...
python web\run.py

pause