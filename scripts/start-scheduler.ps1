Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

$gatePath = Get-ProjectPath 'infrastructure/automation/security-gate.json'
$gate = Get-Content -LiteralPath $gatePath -Raw | ConvertFrom-Json
if (-not $gate.installation_allowed -or -not $gate.execution_allowed) {
    throw "Scheduler start blocked by the recorded APScheduler security gate ($($gate.status)); no process was started."
}
throw 'No approved scheduler runtime is configured. Reassess the exact dependency graph before enabling this script.'
