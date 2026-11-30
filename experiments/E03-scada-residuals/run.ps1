param([int]$ExistingDownloadPid = 0)

$ErrorActionPreference = 'Stop'
$e03Python = Join-Path $PSScriptRoot '../../.venv/Scripts/python.exe'
if ($ExistingDownloadPid -gt 0) {
    $existing = Get-Process -Id $ExistingDownloadPid -ErrorAction SilentlyContinue
    if ($existing) {
        Wait-Process -InputObject $existing
    }
}

& $e03Python -X utf8 (Join-Path $PSScriptRoot 'download.py')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $e03Python -X utf8 (Join-Path $PSScriptRoot 'run.py') --smoke
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $e03Python -X utf8 (Join-Path $PSScriptRoot 'run.py')
exit $LASTEXITCODE
