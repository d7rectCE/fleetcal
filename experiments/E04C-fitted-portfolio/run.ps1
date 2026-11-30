param(
    [int]$Workers = 4,
    [switch]$Smoke
)

$ErrorActionPreference = 'Stop'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:NUMBA_NUM_THREADS = '1'
$python = Join-Path $PSScriptRoot '../../.venv/Scripts/python.exe'
$script = Join-Path $PSScriptRoot 'portfolio.py'
$runArgs = @('--workers', $Workers)
if ($Smoke) { $runArgs += '--smoke' }
& $python -X utf8 $script @runArgs
exit $LASTEXITCODE
