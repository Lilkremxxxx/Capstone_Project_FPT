<#
.SYNOPSIS
    Checks the status of the FinSTAR Multi-Agent Cluster
#>
$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
node (Join-Path $PSScriptRoot "orchestrator.js") status
