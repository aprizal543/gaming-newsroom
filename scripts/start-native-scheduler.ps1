Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')
$backendRoot = Get-ProjectPath 'apps/backend'
$pythonPath = Join-Path $backendRoot '.venv/Scripts/python.exe'
if (-not (Test-Path $pythonPath)) { throw 'Backend virtual environment is missing.' }
$stateName = 'native-scheduler'
$state = Get-ProjectState $stateName
if ($null -ne $state) {
    if (Test-OwnedService $stateName $pythonPath 'app\.modules\.automation\.scheduler_process') { Write-Output 'Native scheduler already running.'; exit 0 }
    throw 'Scheduler ownership record does not match a live project process.'
}
New-Item -ItemType Directory -Path $script:LogRoot -Force | Out-Null
Remove-Item -LiteralPath (Join-Path $script:StateRoot 'native-scheduler.stop') -Force -ErrorAction SilentlyContinue
$process = Start-Process -FilePath $pythonPath -ArgumentList @('-m','app.modules.automation.scheduler_process') -WorkingDirectory $backendRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $script:LogRoot 'scheduler.stdout.log') -RedirectStandardError (Join-Path $script:LogRoot 'scheduler.stderr.log')
Set-ProjectState $stateName ([ordered]@{service=$stateName; project_root=$script:ProjectRoot; process_id=$process.Id; executable=[IO.Path]::GetFullPath($pythonPath); started_at_utc=(Get-Process -Id $process.Id).StartTime.ToUniversalTime().ToString('o')})
Start-Sleep -Milliseconds 700
if ($process.HasExited) { Remove-ProjectState $stateName; throw 'Native scheduler exited during startup; inspect the local project log.' }
Write-Output "Native PostgreSQL scheduler started (PID $($process.Id)); APScheduler remains inactive."
