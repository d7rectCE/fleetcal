$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\..'))
$viewer = Join-Path $root 'experiments\confirmation_viewer'
$parsed = @()
foreach ($name in @('watch.ps1','progress_reader.ps1','shared_read.ps1')) {
    $tokens = $null
    $parseErrors = $null
    $ast = [Management.Automation.Language.Parser]::ParseFile((Join-Path $viewer $name), [ref]$tokens, [ref]$parseErrors)
    if ($parseErrors.Count -ne 0) { throw ($parseErrors | Out-String) }
    $commands = @($ast.FindAll({ param($node) $node -is [Management.Automation.Language.CommandAst] }, $true) | ForEach-Object { $_.GetCommandName() })
    if (@($commands | Where-Object { $_ -in @('Start-Process','Stop-Process','Invoke-Expression','Get-Content') }).Count -gt 0) {
        throw 'Forbidden process control or legacy read in viewer'
    }
    $parsed += @{file=$name; parse_errors=0; commands=$commands}
}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'viewer_syntax.json'), ($parsed | ConvertTo-Json -Depth 6), [Text.UTF8Encoding]::new($false))
'PowerShell syntax and command checks passed'
