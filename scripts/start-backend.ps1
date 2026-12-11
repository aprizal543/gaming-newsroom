param([int] $StartupTimeoutSeconds = 20)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')

$backendRoot = Get-ProjectPath 'apps/backend'
$pythonPath = Join-Path $backendRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonPath -PathType Leaf)) {
    throw 'Backend virtual environment is missing. Run uv sync --locked in apps/backend first.'
}
$listeners = @(Get-ListeningConnections 8000)
if ($listeners.Count -gt 0) {
    $state = Get-ProjectState 'backend'
    if ($null -ne $state -and (Test-OwnedBackend $state $pythonPath)) {
        Write-Output 'Backend is already running as a project-owned process.'
        Wait-HttpEndpoint 'http://127.0.0.1:8000/api/v1/health/live' $StartupTimeoutSeconds | Out-Null
        exit 0
    }
    Assert-PortAvailable 8000
}

$env:PYTHONUNBUFFERED = '1'
New-Item -ItemType Directory -Path $script:LogRoot -Force | Out-Null
$stdoutPath = Join-Path $script:LogRoot 'backend.stdout.log'
$stderrPath = Join-Path $script:LogRoot 'backend.stderr.log'
$process = Start-Process -FilePath $pythonPath `
    -ArgumentList @('-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000') `
    -WorkingDirectory $backendRoot -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput $stdoutPath -RedirectStandardError $stderrPath

$launcherStartedAt = (Get-Process -Id $process.Id).StartTime.ToUniversalTime().ToString('o')
Set-ProjectState 'backend' ([ordered]@{
    service = 'backend'
    project_root = $script:ProjectRoot
    process_id = $process.Id
    launcher_process_id = $process.Id
    launcher_executable = [IO.Path]::GetFullPath($pythonPath)
    launcher_started_at_utc = $launcherStartedAt
    worker_process_id = $null
    bind_address = '127.0.0.1'
    port = 8000
})

try {
    Wait-HttpEndpoint 'http://127.0.0.1:8000/api/v1/health/live' $StartupTimeoutSeconds | Out-Null
    $worker = Get-BackendListener $process.Id
    if ($null -eq $worker) { throw 'Could not verify project-owned backend listener on 127.0.0.1:8000.' }
    $workerStartedAt = (Get-Process -Id ([int]$worker.ProcessId)).StartTime.ToUniversalTime().ToString('o')
    Set-ProjectState 'backend' ([ordered]@{
        service = 'backend'
        project_root = $script:ProjectRoot
        process_id = [int]$worker.ProcessId
        launcher_process_id = $process.Id
        launcher_executable = [IO.Path]::GetFullPath($pythonPath)
        launcher_started_at_utc = $launcherStartedAt
        worker_process_id = [int]$worker.ProcessId
        worker_executable = [IO.Path]::GetFullPath([string]$worker.ExecutablePath)
        worker_started_at_utc = $workerStartedAt
        bind_address = '127.0.0.1'
        port = 8000
    })
    Write-Output "Backend started on http://127.0.0.1:8000 (worker PID $($worker.ProcessId))."
}
catch {
    $worker = Get-BackendListener $process.Id
    if ($null -ne $worker -and [int]$worker.ParentProcessId -eq $process.Id) {
        Stop-Process -Id ([int]$worker.ProcessId) -Force
    }
    if (Test-OwnedBackend (Get-ProjectState 'backend') $pythonPath) {
        Stop-Process -Id $process.Id -Force
    }
    Remove-ProjectState 'backend'
    throw
}
