function Open-SharedReadStream {
    param([Parameter(Mandatory = $true)][string]$Path)
    $sharing = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
    return [IO.FileStream]::new($Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, $sharing)
}

function Read-SharedUtf8 {
    param([Parameter(Mandatory = $true)][string]$Path)
    $stream = $null
    $reader = $null
    try {
        $stream = Open-SharedReadStream -Path $Path
        $reader = [IO.StreamReader]::new($stream, [Text.UTF8Encoding]::new($false, $true), $true)
        return $reader.ReadToEnd()
    } finally {
        if ($null -ne $reader) { $reader.Dispose() }
        if ($null -ne $stream) { $stream.Dispose() }
    }
}
