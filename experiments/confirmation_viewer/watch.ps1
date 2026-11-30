param(
    [switch]$Once,
    [string]$LogPath,
    [string]$ReceiptPath,
    [ValidateRange(1, 60000)][int]$PollMilliseconds = 2000
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
. (Join-Path $PSScriptRoot 'shared_read.ps1')
. (Join-Path $PSScriptRoot 'progress_reader.ps1')
$queue = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\confirmation_queue'))
$logFile = if ($LogPath) { $LogPath } else { Join-Path $queue 'progress.log' }
$receiptFile = if ($ReceiptPath) { $ReceiptPath } else { Join-Path $queue 'launch_2026-11-16.retry1.json' }
$started = [DateTimeOffset]::Now
if (Test-Path -LiteralPath $receiptFile) {
    $receipt = Read-SharedUtf8 -Path $receiptFile | ConvertFrom-Json
    $started = [DateTimeOffset]::Parse($receipt.started)
}
Write-Host 'fleetcal E01P - append-only progress viewer' -ForegroundColor Cyan
Write-Host 'Only progress.log and a static launch receipt are read. Computation is never started here.'
Write-Host 'Closing this window stops only the viewer.'
Write-Host ('Log: ' + $logFile)
$cursor = @{ Offset = [long]0; Pending = [byte[]]@(); Initialized = $false }
$sampleStarted = $null
$sampleCompleted = 0
$waitingPrinted = $false
while ($true) {
    try {
        if (Test-Path -LiteralPath $logFile) {
            $records = @(Read-ProgressRecords -Path $logFile -Cursor $cursor)
            foreach ($s in $records) {
                $done = [int]$s.completed
                $total = [int]$s.total
                if ($null -eq $sampleStarted) {
                    $sampleStarted = [DateTimeOffset]::Now
                    $sampleCompleted = $done
                }
                $elapsed = [DateTimeOffset]::Now - $started
                $eta = 'waiting for new progress in this viewer session'
                if ($done -gt $sampleCompleted) {
                    $sampleElapsed = [DateTimeOffset]::Now - $sampleStarted
                    $remaining = [TimeSpan]::FromSeconds($sampleElapsed.TotalSeconds * ($total - $done) / ($done - $sampleCompleted))
                    $eta = '{0:0.00} h (rough, this viewer session)' -f $remaining.TotalHours
                }
                $percent = if ($total -gt 0) { 100.0 * $done / $total } else { 0.0 }
                Write-Host ('[{0}] {1} | chunks {2}/{3} ({4:0.00}%) | workers {5} | elapsed since receipt {6:0.00} h (includes downtime) | ETA {7}' -f $s.updated, $s.state, $done, $total, $percent, $s.workers, $elapsed.TotalHours, $eta)
                if ($s.error) { Write-Host ([string]$s.error) -ForegroundColor Red }
                if ($s.state -in @('complete', 'failed', 'summary_failed')) {
                    if ($s.state -eq 'complete') {
                        Write-Host 'Finished. Numerical results still require review.' -ForegroundColor Green
                    } else {
                        Write-Host 'Runner stopped with an error. Do not automatically restart it.' -ForegroundColor Red
                    }
                    return
                }
            }
        } elseif (-not $waitingPrinted) {
            Write-Host 'Waiting for the append-only progress log...'
            $waitingPrinted = $true
        }
    } catch {
        if ($Once) { throw }
        Write-Host ('Viewer read warning: ' + $_.Exception.Message) -ForegroundColor Yellow
    }
    if ($Once) { return }
    Start-Sleep -Milliseconds $PollMilliseconds
}
