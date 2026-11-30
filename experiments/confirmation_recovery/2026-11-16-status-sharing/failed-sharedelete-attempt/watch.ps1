param(
    [switch]$Once,
    [string]$StatusPath,
    [string]$ReceiptPath
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'shared_read.ps1')
$queue = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\confirmation_queue'))
$statusFile = if ($StatusPath) { $StatusPath } else { Join-Path $queue 'status.json' }
$receiptFile = if ($ReceiptPath) { $ReceiptPath } else { Join-Path $queue 'launch_2026-11-16.retry1.json' }
$started = [DateTimeOffset]::Now
if (Test-Path -LiteralPath $receiptFile) {
    $receipt = Read-SharedUtf8 -Path $receiptFile | ConvertFrom-Json
    $started = [DateTimeOffset]::Parse($receipt.started)
}
Write-Host 'fleetcal E01P - live progress' -ForegroundColor Cyan
Write-Host 'This window only reads status and the launch receipt; it never starts computation.'
Write-Host 'Closing it does NOT stop the experiment. Ctrl+C stops only this viewer.'
Write-Host ('Log: ' + (Join-Path $queue 'progress.log'))
Write-Host ''
$last = ''
$sampleStarted = $null
$sampleCompleted = 0
while ($true) {
    try {
        if (-not (Test-Path -LiteralPath $statusFile)) {
            if ($last -ne 'waiting') { Write-Host 'Waiting for runner status...'; $last = 'waiting' }
        } else {
            $text = Read-SharedUtf8 -Path $statusFile
            if ($text -ne $last) {
                $s = $text | ConvertFrom-Json
                $done = [int]$s.completed
                $total = [int]$s.total
                $percent = if ($total -gt 0) { 100.0 * $done / $total } else { 0.0 }
                $elapsed = [DateTimeOffset]::Now - $started
                if ($null -eq $sampleStarted) {
                    $sampleStarted = [DateTimeOffset]::Now
                    $sampleCompleted = $done
                }
                $eta = 'waiting for new progress in this viewer session'
                if ($done -gt $sampleCompleted) {
                    $sampleElapsed = [DateTimeOffset]::Now - $sampleStarted
                    $remaining = [TimeSpan]::FromSeconds($sampleElapsed.TotalSeconds * ($total - $done) / ($done - $sampleCompleted))
                    $eta = '{0:0.00} h (rough, this viewer session)' -f $remaining.TotalHours
                }
                $line = '[{0}] {1} | chunks {2}/{3} ({4:0.00}%) | workers {5} | elapsed since receipt {6:0.00} h (includes downtime) | ETA {7}' -f $s.updated, $s.state, $done, $total, $percent, $s.workers, $elapsed.TotalHours, $eta
                Write-Host $line
                if ($s.error) { Write-Host ([string]$s.error) -ForegroundColor Red }
                $last = $text
                if ($s.state -in @('complete', 'failed', 'summary_failed')) {
                    if ($s.state -eq 'complete') {
                        Write-Host 'Finished. Numerical results still require review.' -ForegroundColor Green
                    } else {
                        Write-Host 'Runner stopped with an error. Do not automatically restart it.' -ForegroundColor Red
                    }
                    break
                }
            }
        }
    } catch {
        if ($Once) { throw }
        Write-Host ('Viewer read warning: ' + $_.Exception.Message) -ForegroundColor Yellow
    }
    if ($Once) { break }
    Start-Sleep -Seconds 2
}
