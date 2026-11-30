function Read-ProgressRecords {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][hashtable]$Cursor
    )
    $stream = $null
    try {
        $stream = Open-SharedReadStream -Path $Path
        if ($stream.Length -lt $Cursor.Offset) {
            $Cursor.Offset = [long]0
            $Cursor.Pending = [byte[]]@()
            $Cursor.Initialized = $false
        }
        [void]$stream.Seek($Cursor.Offset, [IO.SeekOrigin]::Begin)
        $length = [int]($stream.Length - $Cursor.Offset)
        $incoming = [byte[]]::new($length)
        $received = 0
        while ($received -lt $length) {
            $count = $stream.Read($incoming, $received, $length - $received)
            if ($count -eq 0) { break }
            $received += $count
        }
        $Cursor.Offset += $received
    } finally {
        if ($null -ne $stream) { $stream.Dispose() }
    }
    $buffer = [byte[]]::new($Cursor.Pending.Length + $received)
    [Array]::Copy($Cursor.Pending, 0, $buffer, 0, $Cursor.Pending.Length)
    [Array]::Copy($incoming, 0, $buffer, $Cursor.Pending.Length, $received)
    $lastNewline = [Array]::LastIndexOf($buffer, [byte]10)
    if ($lastNewline -lt 0) {
        $Cursor.Pending = $buffer
        return
    }
    $pending = [byte[]]::new($buffer.Length - $lastNewline - 1)
    [Array]::Copy($buffer, $lastNewline + 1, $pending, 0, $pending.Length)
    $Cursor.Pending = $pending
    # Decode only newline-terminated bytes: a split UTF-8 codepoint stays pending, unchanged.
    $content = [Text.UTF8Encoding]::new($false, $true).GetString($buffer, 0, $lastNewline + 1)
    $lines = @($content.Split([char]10) | Where-Object { $_.Trim().Length -gt 0 })
    if (-not $Cursor.Initialized -and $lines.Count -gt 0) {
        $lines = @($lines[-1])
        $Cursor.Initialized = $true
    }
    foreach ($line in $lines) { $line | ConvertFrom-Json }
}
