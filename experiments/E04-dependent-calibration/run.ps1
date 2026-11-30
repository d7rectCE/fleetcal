param(
    [string]$Design = 'design-development.json',
    [int]$Workers = 8
)

$ErrorActionPreference = 'Stop'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:NUMBA_NUM_THREADS = '1'
$e04Python = Join-Path $PSScriptRoot '../../.venv/Scripts/python.exe'
& $e04Python -X utf8 (Join-Path $PSScriptRoot 'run.py') (Join-Path $PSScriptRoot $Design) --workers $Workers
exit $LASTEXITCODE
