$ErrorActionPreference = 'Stop'
$auditDirectory = $PSScriptRoot
$codeDirectory = Split-Path (Split-Path $auditDirectory -Parent) -Parent
$auditInterpreter = Join-Path $codeDirectory '.venv/Scripts/python.exe'
$auditEntry = Join-Path $auditDirectory 'validate_completed.py'
& $auditInterpreter -B -X utf8 $auditEntry
$auditExit = $LASTEXITCODE
$auditExit | Set-Content -Encoding UTF8 (Join-Path $auditDirectory 'exit_code.txt')
exit $auditExit
