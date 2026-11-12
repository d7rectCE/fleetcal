@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -Command "Get-Content -Encoding UTF8 -Tail 15 results\progress.log"
pause
