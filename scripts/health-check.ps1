Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

foreach ($check in @(
    @{ Name = 'backend liveness'; Uri = 'http://127.0.0.1:8000/api/v1/health/live' },
    @{ Name = 'backend readiness'; Uri = 'http://127.0.0.1:8000/api/v1/health/ready' }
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

$gate = Get-Content -LiteralPath (Get-ProjectPath 'infrastructure/prefect/security-gate.json') -Raw | ConvertFrom-Json
Write-Output "Prefect installation/execution gate: $($gate.status)"
