Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

$dashboardNode = Get-ProjectPath '.runtime/node/node.exe'
$dashboardState = Get-ProjectState 'dashboard'
if ($null -eq $dashboardState) { Write-Output 'Dashboard: no project ownership record.' }
elseif (-not (Get-Process -Id ([int]$dashboardState.process_id) -ErrorAction SilentlyContinue)) {
    Remove-ProjectState 'dashboard'
    Write-Output 'Dashboard: process already stopped; stale state removed.'
}
elseif (Test-OwnedService 'dashboard' $dashboardNode 'vite[/\\]bin[/\\]vite\.js.*--host 127\.0\.0\.1.*--port 5173') {
    Stop-Process -Id ([int]$dashboardState.process_id) -Force
    Remove-ProjectState 'dashboard'
    Write-Output 'Dashboard: stopped project-owned process.'
}
else { Write-Warning 'Dashboard PID did not match project ownership metadata; left running.' }

$backendPython = Get-ProjectPath 'apps/backend/.venv/Scripts/python.exe'
$backendState = Get-ProjectState 'backend'
if ($null -eq $backendState) { Write-Output 'Backend: no project ownership record.' }
elseif (-not (Get-Process -Id ([int]$backendState.process_id) -ErrorAction SilentlyContinue)) {
    if (($backendState.PSObject.Properties.Name -contains 'launcher_process_id') -and
        (Test-OwnedBackendLauncher $backendState $backendPython)) {
        Stop-Process -Id ([int]$backendState.launcher_process_id) -Force
        Remove-ProjectState 'backend'
        Write-Output 'Backend: stopped remaining project-owned launcher and cleared stale worker state.'
    } else {
        Remove-ProjectState 'backend'
        Write-Output 'Backend: process already stopped; stale state removed.'
    }
}
elseif (Test-OwnedBackend $backendState $backendPython) {
    if ($backendState.PSObject.Properties.Name -contains 'launcher_process_id') {
        Stop-Process -Id ([int]$backendState.process_id) -Force
        if (Get-Process -Id ([int]$backendState.launcher_process_id) -ErrorAction SilentlyContinue) {
            Stop-Process -Id ([int]$backendState.launcher_process_id) -Force
        }
    } else {
        $worker = Get-BackendListener ([int]$backendState.process_id)
        if ($null -ne $worker) { Stop-Process -Id ([int]$worker.ProcessId) -Force }
        Stop-Process -Id ([int]$backendState.process_id) -Force
    }
    Remove-ProjectState 'backend'
    Write-Output 'Backend: stopped project-owned process.'
}
else { Write-Warning 'Backend PID did not match project ownership metadata; left running.' }

$nodePath = Get-ProjectPath '.runtime/node/node.exe'
$n8nState = Get-ProjectState 'n8n'
if ($null -eq $n8nState) { Write-Output 'n8n: no project ownership record.' }
elseif (-not (Get-Process -Id ([int]$n8nState.process_id) -ErrorAction SilentlyContinue)) {
    Remove-ProjectState 'n8n'
    Write-Output 'n8n: process already stopped; stale state removed.'
}
elseif (Test-OwnedService 'n8n' $nodePath 'n8n[/\\]bin[/\\]n8n') {
    Stop-Process -Id ([int]$n8nState.process_id) -Force
    Remove-ProjectState 'n8n'
    Write-Output 'n8n: stopped project-owned process.'
}
else { Write-Warning 'n8n PID did not match project ownership metadata; left running.' }

& (Join-Path $PSScriptRoot 'stop-automation.ps1')
