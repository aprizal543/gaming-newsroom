Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

foreach ($check in @(
    @{ Name = 'backend liveness'; Uri = 'http://127.0.0.1:8000/api/v1/health/live' },
    @{ Name = 'backend readiness'; Uri = 'http://127.0.0.1:8000/api/v1/health/ready' },
    @{ Name = 'dashboard'; Uri = 'http://127.0.0.1:5173' }
)) {
    try {
        $response = Invoke-WebRequest -Uri $check.Uri -TimeoutSec 3 -UseBasicParsing
        Write-Output "$($check.Name): HTTP $([int]$response.StatusCode)"
    }
    catch {
        $status = $null
        if ($_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
        if ($null -ne $status) { Write-Output "$($check.Name): HTTP $status" }
        else { Write-Output "$($check.Name): UNAVAILABLE" }
    }
}

try {
    $automation = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/v1/automation/status' -TimeoutSec 3
    $schedulerOnline = @($automation.scheduler | Where-Object { $_.online }).Count
    $workerOnline = @($automation.workers | Where-Object { $_.online }).Count
    Write-Output "automation: database $($automation.database); scheduler heartbeats online $schedulerOnline; workers online $workerOnline; writes enabled $($automation.writes_enabled)"
} catch {
    Write-Output 'automation: state unavailable'
}

$gate = Get-Content -LiteralPath (Get-ProjectPath 'infrastructure/automation/security-gate.json') -Raw | ConvertFrom-Json
Write-Output "APScheduler installation/execution gate: $($gate.status)"
