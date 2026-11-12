@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
"%~dp0..\..\.venv\Scripts\python.exe" -X utf8 report.py
start "" "%~dp0report\REPORT.md"
