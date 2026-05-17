@echo off
title  Security Gateway Automator
echo ===================================================
echo [!] STARTING  SECURITY GATEWAY SERVER...
echo ===================================================

:: 1. Background mein server ko chalane ke liye naya window open karein ge
start /b python -m app.main

:: 2. Server ko properly initialize hone ke liye 3 seconds ka wait karein ge
timeout /t 3 /nobreak >nul

echo ===================================================
echo [^+] SERVER ACTIVE! OPENING  DASHBOARD...
echo ===================================================

:: 3. Apne default browser mein direct hamari custom web link open karein ge
start http://localhost:8000/

echo [^+] Operation Successful. Keep this window open while using the app.
pause