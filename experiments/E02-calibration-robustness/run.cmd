@echo off
chcp 65001 >nul
title fleetcal E02 queue - do not close until finished (finished parts are saved)
cd /d "%~dp0"
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set NUMBA_NUM_THREADS=1
set PYTHONIOENCODING=utf-8
"%~dp0..\..\.venv\Scripts\python.exe" -X utf8 run_queue.py --workers 3
echo.
echo Queue finished. Report: report\REPORT.md
pause
