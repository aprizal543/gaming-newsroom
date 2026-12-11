param([int] $StartupTimeoutSeconds = 20, [switch] $IncludeAutomation)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

& (Join-Path $PSScriptRoot 'start-backend.ps1') -StartupTimeoutSeconds $StartupTimeoutSeconds
& (Join-Path $PSScriptRoot 'start-dashboard.ps1') -StartupTimeoutSeconds $StartupTimeoutSeconds
if ($IncludeAutomation) { & (Join-Path $PSScriptRoot 'start-automation.ps1') }
Write-Output 'Backend and dashboard are running on loopback. Native automation is opt-in; APScheduler remains inactive.'
