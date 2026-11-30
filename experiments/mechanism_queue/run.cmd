@echo off
chcp 65001 >nul
title fleetcal E01E-F-G-H mechanisms - keep this window open
cd /d "%~dp0"
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set NUMBA_NUM_THREADS=1
set PYTHONIOENCODING=utf-8
"%~dp0..\..\.venv\Scripts\python.exe" -X utf8 run_queue.py --workers 6
echo.
echo Queue exit code: %ERRORLEVEL%
echo Results and status are saved. Press any key to close.
pause
