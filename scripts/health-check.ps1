Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

foreach ($check in @(
    @{ Name = 'backend liveness'; Uri = 'http://127.0.0.1:8000/api/v1/health/live' },
    @{ Name = 'backend readiness'; Uri = 'http://127.0.0.1:8000/api/v1/health/ready' },
    @{ Name = 'n8n health'; Uri = 'http://127.0.0.1:5678/healthz' }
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

$gate = Get-Content -LiteralPath (Get-ProjectPath 'infrastructure/n8n/security-gate.json') -Raw | ConvertFrom-Json
Write-Output "n8n installation/security gate: $($gate.status)"
