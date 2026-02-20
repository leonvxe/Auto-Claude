@echo off
title Auto-Claude Launcher

echo [1/3] Checking and stopping conflicting processes...
taskkill /F /IM electron.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/3] Starting application...
call npm start

echo [3/3] Application exited. Press any key to close window...
pause >nul
