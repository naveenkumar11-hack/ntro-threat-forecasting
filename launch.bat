@echo off
title NTRO Threat Forecasting System Launcher
echo [1/3] Starting Backend FastAPI + Sniffer Engine...
start cmd /k "py server.py"

echo [2/3] Waiting for Backend to Initialize...
timeout /t 3 /nobreak >nul

echo [3/3] Opening Telemetry Web Dashboard...
start "" "index.html"

echo [+] System is live and capturing telemetry.
pause