@echo off
chcp 65001 >nul
title fleetcal M-N-O - LIVE PROGRESS
cd /d "%~dp0"
echo fleetcal M-N-O: live log of the running queue.
echo This window does not start another calculation.
echo Closing this viewer will NOT stop the background queue.
echo.
powershell.exe -NoProfile -Command "Get-Content -LiteralPath 'progress.log' -Encoding UTF8 -Tail 20 -Wait"
