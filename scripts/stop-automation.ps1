Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
$backendPython = [IO.Path]::GetFullPath((Get-ProjectPath 'apps/backend/.venv/Scripts/python.exe'))
foreach ($name in @('worker','native-scheduler')) {
    $state = Get-ProjectState $name
    if ($null -eq $state) { Write-Output "${name}: no ownership record."; continue }
    if (-not (Get-Process -Id ([int]$state.process_id) -ErrorAction SilentlyContinue)) {
        Remove-ProjectState $name
        Write-Output "${name}: stale ownership record removed; process already exited."
        continue
    }
    $pattern = if ($name -eq 'worker') { 'app\.modules\.automation\.runner worker' } else { 'app\.modules\.automation\.scheduler_process' }
    if (-not (Test-OwnedService $name $backendPython $pattern)) {
        throw "$name ownership identity mismatch; process was not stopped."
    }
    $stopPath = Join-Path $script:StateRoot "$name.stop"
    New-Item -ItemType File -Path $stopPath -Force | Out-Null
    $deadline = [DateTime]::UtcNow.AddSeconds(10)
    while ([DateTime]::UtcNow -lt $deadline -and (Get-Process -Id ([int]$state.process_id) -ErrorAction SilentlyContinue)) { Start-Sleep -Milliseconds 200 }
    if (Get-Process -Id ([int]$state.process_id) -ErrorAction SilentlyContinue) { throw "$name did not stop gracefully; it was not force-terminated." }
    Remove-ProjectState $name
    Write-Output "${name}: stopped gracefully."
}
