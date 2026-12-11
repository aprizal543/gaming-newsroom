param([int] $StartupTimeoutSeconds = 20)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

& (Join-Path $PSScriptRoot 'start-backend.ps1') -StartupTimeoutSeconds $StartupTimeoutSeconds
try {
    & (Join-Path $PSScriptRoot 'start-n8n.ps1')
}
catch {
    Write-Warning "Development environment is partial: backend is running; n8n is blocked or unavailable. $($_.Exception.Message)"
    exit 2
}
