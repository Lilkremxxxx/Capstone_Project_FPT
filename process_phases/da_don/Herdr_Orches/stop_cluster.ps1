<#
.SYNOPSIS
    Gracefully stops the FinSTAR Herdr server daemon
#>
$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
node (Join-Path $PSScriptRoot "orchestrator.js") stop
