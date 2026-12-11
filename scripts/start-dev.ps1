param([int] $StartupTimeoutSeconds = 20)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

& (Join-Path $PSScriptRoot 'start-backend.ps1') -StartupTimeoutSeconds $StartupTimeoutSeconds
Write-Warning 'Backend is running. Workflow orchestration is unavailable: n8n is inactive and Prefect is blocked by the dependency security gate.'
exit 2
