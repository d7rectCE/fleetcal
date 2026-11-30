$ErrorActionPreference = 'Stop'
$queue = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\confirmation_queue'))
$statusFile = Join-Path $queue 'status.json'
$receiptFile = Join-Path $queue 'launch_2026-11-16.retry1.json'
$started = [DateTimeOffset]::Now
if (Test-Path -LiteralPath $receiptFile) {
    $receipt = Get-Content -LiteralPath $receiptFile -Raw -Encoding UTF8 | ConvertFrom-Json
    $started = [DateTimeOffset]::Parse($receipt.started)
}
Write-Host 'fleetcal E01P - live progress' -ForegroundColor Cyan
Write-Host 'This window only reads status.json and progress.log.'
Write-Host 'Closing it does NOT stop the experiment. Ctrl+C stops only this viewer.'
Write-Host ('Log: ' + (Join-Path $queue 'progress.log'))
Write-Host ''
$last = ''
while ($true) {
    try {
        if (-not (Test-Path -LiteralPath $statusFile)) {
            if ($last -ne 'waiting') { Write-Host 'Waiting for runner status...'; $last = 'waiting' }
        } else {
            $text = Get-Content -LiteralPath $statusFile -Raw -Encoding UTF8
            if ($text -ne $last) {
                $s = $text | ConvertFrom-Json
                $done = [int]$s.completed
                $total = [int]$s.total
                $percent = if ($total -gt 0) { 100.0 * $done / $total } else { 0.0 }
                $elapsed = [DateTimeOffset]::Now - $started
                $eta = 'warming up'
                if ($done -gt 0) {
                    $remaining = [TimeSpan]::FromSeconds($elapsed.TotalSeconds * ($total - $done) / $done)
                    $eta = '{0:0.00} h (rough)' -f $remaining.TotalHours
                }
                $line = '[{0}] {1} | chunks {2}/{3} ({4:0.00}%) | workers {5} | elapsed {6:0.00} h | ETA {7}' -f $s.updated, $s.state, $done, $total, $percent, $s.workers, $elapsed.TotalHours, $eta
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
        Write-Host ('Viewer read warning: ' + $_.Exception.Message) -ForegroundColor Yellow
    }
    Start-Sleep -Seconds 2
}
