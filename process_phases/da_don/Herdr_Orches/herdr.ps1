<#
.SYNOPSIS
    FinSTAR Herdr CLI Wrapper
.DESCRIPTION
    Launches Herdr with project-specific config and environment variables.
#>
[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Arguments
)

$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$env:HERDR_CONFIG_PATH = Join-Path $PSScriptRoot "config.toml"

# Ensure Anaconda paths for python subprocesses
$condaPaths = @(
    "C:\ProgramData\anaconda3",
    "C:\ProgramData\anaconda3\Scripts",
    "C:\ProgramData\anaconda3\Library\bin"
)
foreach ($p in $condaPaths) {
    if ((Test-Path $p) -and ($env:PATH -notlike "*$p*")) {
        $env:PATH = "$p;$env:PATH"
    }
}

$herdrBin = Join-Path $PSScriptRoot "bin\herdr.exe"
if (-not (Test-Path $herdrBin)) {
    Write-Error "Herdr binary not found at $herdrBin"
    exit 1
}

& $herdrBin @Arguments
exit $LASTEXITCODE
