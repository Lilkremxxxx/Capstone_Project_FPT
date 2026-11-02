<#
.SYNOPSIS
    Starts the FinSTAR AI Capstone Multi-Agent Cluster via Herdr
.DESCRIPTION
    Provisions the session and opens the interactive Herdr workspace terminal.
#>
[CmdletBinding()]
param(
    [string]$Session = "finstar-cluster"
)

$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  FinSTAR Multi-Agent Cluster Launcher (via Herdr)        " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Provision configuration & topology
node (Join-Path $PSScriptRoot "orchestrator.js") provision

# 2. Attach or launch Herdr session
Write-Host "`n[Launcher] Launching Herdr interactive session: $Session..." -ForegroundColor Green
& (Join-Path $PSScriptRoot "herdr.ps1") --session $Session
