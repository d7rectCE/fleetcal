@echo off
chcp 65001 >nul
title fleetcal E01M-N-O independent queue
cd /d "%~dp0"
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set NUMBA_NUM_THREADS=1
set PYTHONIOENCODING=utf-8
"%~dp0..\..\.venv\Scripts\python.exe" -X utf8 run_queue.py --workers 4
set queue_exit=%ERRORLEVEL%
echo Queue exit code: %queue_exit%
exit /b %queue_exit%
