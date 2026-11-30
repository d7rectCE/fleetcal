$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..'))
$viewer = Join-Path $root 'experiments\confirmation_viewer'
$python = Join-Path $root '.venv\Scripts\python.exe'
$writer = Join-Path $PSScriptRoot 'scratch_writer.py'
. (Join-Path $viewer 'shared_read.ps1')
$scratch = Join-Path $PSScriptRoot 'scratch'
if (Test-Path -LiteralPath $scratch) { throw 'Scratch already exists; preserve previous evidence' }
[IO.Directory]::CreateDirectory($scratch) | Out-Null
$status = Join-Path $scratch 'status.json'
$utf8 = [Text.UTF8Encoding]::new($false)
[IO.File]::WriteAllText($status, '{"seq":0}', $utf8)
$results = [ordered]@{started_local=[DateTimeOffset]::Now.ToString('o')}

# Negative control: omit delete sharing, keep the handle open across a separate OS writer.
$handle = [IO.FileStream]::new($status, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
try {
    $output = & $python -B -X utf8 $writer --path $status
    $code = $LASTEXITCODE
} finally { $handle.Dispose() }
$negative = $output | ConvertFrom-Json
if ($code -ne 3 -or $negative.success -ne $false -or $negative.winerror -notin @(5,32)) {
    throw ('Negative control did not reject replace: ' + $output)
}
if ((Read-SharedUtf8 $status | ConvertFrom-Json).seq -ne 0) { throw 'Negative control changed target' }
$results.negative_control = @{exit_code=$code; result=$negative; target_unchanged=$true}

# The actual new reader helper supplies this FileStream; hold it while Python replaces the file.
$handle = Open-SharedReadStream -Path $status
try {
    $output = & $python -B -X utf8 $writer --path $status
    $code = $LASTEXITCODE
    if ($code -ne 0) { throw ('Delete-sharing replacement failed: ' + $output) }
    $reader = [IO.StreamReader]::new($handle, $utf8, $true, 1024, $true)
    try { $oldVersion = $reader.ReadToEnd() | ConvertFrom-Json } finally { $reader.Dispose() }
    if ($oldVersion.seq -ne 0) { throw 'Held handle did not retain consistent old version' }
} finally { $handle.Dispose() }
if ((Read-SharedUtf8 $status | ConvertFrom-Json).seq -ne 1) { throw 'New pathname did not show new version' }
$results.compatible_held_reader = @{exit_code=$code; result=($output | ConvertFrom-Json); old_handle_consistent=$true}

# Concurrent bounded stress. Only this owned scratch writer is started, without a visible window.
$stdout = Join-Path $PSScriptRoot 'stress.stdout.log'
$stderr = Join-Path $PSScriptRoot 'stress.stderr.log'
$arguments = '-B -X utf8 "' + $writer + '" --path "' + $status + '" --writes 200 --start 2'
$process = Start-Process -FilePath $python -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
$deadline = [DateTimeOffset]::Now.AddSeconds(30)
$reads = 0
$lastSeq = 1
try {
    while (-not $process.HasExited) {
        if ([DateTimeOffset]::Now -gt $deadline) { throw 'Scratch writer exceeded 30s' }
        $row = Read-SharedUtf8 -Path $status | ConvertFrom-Json
        if ($row.seq -lt $lastSeq -or $row.seq -gt 201) { throw 'Invalid stress sequence' }
        $lastSeq = $row.seq
        $reads++
        Start-Sleep -Milliseconds 1
    }
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) { throw 'Scratch writer failed' }
} finally {
    if (-not $process.HasExited) { $process.Kill(); $process.WaitForExit() }
}
$last = Read-SharedUtf8 -Path $status | ConvertFrom-Json
if ($reads -eq 0 -or $last.seq -ne 201) { throw 'Incomplete stress test' }
$results.stress = @{writes=200; reads=$reads; final_seq=$last.seq; writer_exit=$process.ExitCode; parse_errors=0}

# Disposed helper releases the handle, permitting ordinary cleanup of this exact scratch file.
[IO.File]::Delete($status)
if (Test-Path -LiteralPath $status) { throw 'Cleanup did not release status file' }
$results.cleanup = $true
$results.finished_local = [DateTimeOffset]::Now.ToString('o')
$results.NOT_RESUMED = $true
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'sharing_validation.json'), ($results | ConvertTo-Json -Depth 8), $utf8)
$results | ConvertTo-Json -Depth 8
