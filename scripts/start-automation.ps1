Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
& (Join-Path $PSScriptRoot 'start-native-scheduler.ps1')
& (Join-Path $PSScriptRoot 'start-worker.ps1')
Write-Output 'Native PostgreSQL scheduler and single-concurrency worker started; APScheduler was not installed or used.'
