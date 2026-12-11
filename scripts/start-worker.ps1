Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')
$backendRoot = Get-ProjectPath 'apps/backend'
$pythonPath = Join-Path $backendRoot '.venv/Scripts/python.exe'
if (-not (Test-Path $pythonPath)) { throw 'Backend virtual environment is missing.' }
$stateName = 'worker'
$state = Get-ProjectState $stateName
if ($null -ne $state) {
    if (Test-OwnedService $stateName $pythonPath 'app\.modules\.automation\.runner worker') { Write-Output 'Native worker already running.'; exit 0 }
    throw 'Worker ownership record does not match a live project process; refusing to start another.'
}
New-Item -ItemType Directory -Path $script:LogRoot -Force | Out-Null
Remove-Item -LiteralPath (Join-Path $script:StateRoot "worker.stop") -Force -ErrorAction SilentlyContinue
$process = Start-Process -FilePath $pythonPath -ArgumentList @('-m','app.modules.automation.runner','worker') -WorkingDirectory $backendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $script:LogRoot 'worker.stdout.log') -RedirectStandardError (Join-Path $script:LogRoot 'worker.stderr.log')
Set-ProjectState $stateName ([ordered]@{service=$stateName; project_root=$script:ProjectRoot; process_id=$process.Id; executable=[IO.Path]::GetFullPath($pythonPath); started_at_utc=(Get-Process -Id $process.Id).StartTime.ToUniversalTime().ToString('o')})
Start-Sleep -Milliseconds 700
if ($process.HasExited) { Remove-ProjectState $stateName; throw 'Native worker exited during startup; inspect its project-local log.' }
Write-Output "Native worker started (PID $($process.Id), concurrency 1)."

