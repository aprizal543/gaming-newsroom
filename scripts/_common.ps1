Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$script:RuntimeRoot = Join-Path $script:ProjectRoot '.runtime'
$script:StateRoot = Join-Path $script:RuntimeRoot 'state'
$script:LogRoot = Join-Path $script:RuntimeRoot 'logs'

function Get-ProjectPath([string] $RelativePath) {
    return Join-Path $script:ProjectRoot $RelativePath
}

function Get-ProjectState([string] $Name) {
    $statePath = Join-Path $script:StateRoot "$Name.json"
    if (-not (Test-Path -LiteralPath $statePath -PathType Leaf)) { return $null }
    try { return Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json }
    catch { throw "Invalid project service state file: $statePath" }
}

function Set-ProjectState([string] $Name, [object] $State) {
    New-Item -ItemType Directory -Path $script:StateRoot -Force | Out-Null
    $statePath = Join-Path $script:StateRoot "$Name.json"
    $temporaryPath = "$statePath.tmp"
    $State | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $temporaryPath -Encoding UTF8
    Move-Item -LiteralPath $temporaryPath -Destination $statePath -Force
}

function Remove-ProjectState([string] $Name) {
    $statePath = Join-Path $script:StateRoot "$Name.json"
    if (Test-Path -LiteralPath $statePath -PathType Leaf) {
        Remove-Item -LiteralPath $statePath -Force
    }
}

function Get-ListeningConnections([int] $Port) {
    return @(Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue)
}

function Get-ProcessCommandLine([int] $ProcessId) {
    $processInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $ProcessId" -ErrorAction SilentlyContinue
    if ($null -eq $processInfo) { return $null }
    return $processInfo
}

function Test-OwnedService([string] $Name, [string] $ExpectedExecutable, [string] $ExpectedCommandPattern) {
    $state = Get-ProjectState $Name
    if ($null -eq $state) { return $false }
    $processInfo = Get-ProcessCommandLine ([int]$state.process_id)
    if ($null -eq $processInfo) { return $false }
    try {
        $actualExe = [IO.Path]::GetFullPath([string]$processInfo.ExecutablePath)
        $expectedExe = [IO.Path]::GetFullPath($ExpectedExecutable)
        $actualStart = (Get-Process -Id ([int]$state.process_id)).StartTime.ToUniversalTime()
        $recordedStart = [DateTime]::Parse([string]$state.started_at_utc).ToUniversalTime()
    }
    catch { return $false }
    if (-not $actualExe.Equals($expectedExe, [StringComparison]::OrdinalIgnoreCase)) { return $false }
    if ([Math]::Abs(($actualStart - $recordedStart).TotalSeconds) -gt 3) { return $false }
    return ([string]$processInfo.CommandLine -match $ExpectedCommandPattern)
}

function Test-OwnedBackendLauncher([object] $State, [string] $ExpectedLauncher) {
    $launcherId = if ($State.PSObject.Properties.Name -contains 'launcher_process_id') {
        [int]$State.launcher_process_id
    } else { [int]$State.process_id }
    $launcher = Get-ProcessCommandLine $launcherId
    if ($null -eq $launcher) { return $false }
    try {
        $launcherExe = [IO.Path]::GetFullPath([string]$launcher.ExecutablePath)
        $expectedExe = [IO.Path]::GetFullPath($ExpectedLauncher)
        $launcherStart = (Get-Process -Id $launcherId).StartTime.ToUniversalTime()
        $startedAtProperty = if ($State.PSObject.Properties.Name -contains 'launcher_started_at_utc') {
            [string]$State.launcher_started_at_utc
        } else { [string]$State.started_at_utc }
        $recordedStart = [DateTime]::Parse($startedAtProperty).ToUniversalTime()
    }
    catch { return $false }
    if (-not $launcherExe.Equals($expectedExe, [StringComparison]::OrdinalIgnoreCase)) { return $false }
    if ([Math]::Abs(($launcherStart - $recordedStart).TotalSeconds) -gt 3) { return $false }
    return ([string]$launcher.CommandLine -match 'uvicorn app\.main:app')
}

function Test-OwnedBackend([object] $State, [string] $ExpectedLauncher) {
    if (-not (Test-OwnedBackendLauncher $State $ExpectedLauncher)) { return $false }
    $launcherId = if ($State.PSObject.Properties.Name -contains 'launcher_process_id') {
        [int]$State.launcher_process_id
    } else { [int]$State.process_id }

    $workerId = 0
    if ($State.PSObject.Properties.Name -contains 'worker_process_id' -and
        $null -ne $State.worker_process_id) { $workerId = [int]$State.worker_process_id }
    if ($workerId -eq 0) { return $true }
    $worker = Get-ProcessCommandLine $workerId
    if ($null -eq $worker -or [int]$worker.ParentProcessId -ne $launcherId) { return $false }
    if ([string]$worker.CommandLine -notmatch 'uvicorn app\.main:app.*--host 127\.0\.0\.1.*--port 8000') { return $false }
    try {
        $workerExe = [IO.Path]::GetFullPath([string]$worker.ExecutablePath)
        $expectedWorkerExe = [IO.Path]::GetFullPath([string]$State.worker_executable)
        $workerStart = (Get-Process -Id $workerId).StartTime.ToUniversalTime()
        $recordedWorkerStart = [DateTime]::Parse([string]$State.worker_started_at_utc).ToUniversalTime()
    }
    catch { return $false }
    return $workerExe.Equals($expectedWorkerExe, [StringComparison]::OrdinalIgnoreCase) -and
        [Math]::Abs(($workerStart - $recordedWorkerStart).TotalSeconds) -le 3
}

function Get-BackendListener([int] $LauncherId) {
    foreach ($connection in @(Get-ListeningConnections 8000)) {
        if ($connection.LocalAddress -ne '127.0.0.1') { continue }
        $worker = Get-ProcessCommandLine ([int]$connection.OwningProcess)
        if ($null -ne $worker -and [int]$worker.ParentProcessId -eq $LauncherId -and
            [string]$worker.CommandLine -match 'uvicorn app\.main:app.*--host 127\.0\.0\.1.*--port 8000') {
            return $worker
        }
    }
    return $null
}

function Assert-PortAvailable([int] $Port) {
    $listeners = @(Get-ListeningConnections $Port)
    if ($listeners.Count -gt 0) {
        $owners = ($listeners | Select-Object -ExpandProperty OwningProcess -Unique) -join ', '
        throw "Port $Port is already listening (PID $owners). No process was stopped."
    }
}

function Wait-HttpEndpoint([string] $Uri, [int] $TimeoutSeconds = 20) {
    $deadline = [DateTime]::UtcNow.AddSeconds($TimeoutSeconds)
    do {
        try {
            $response = Invoke-WebRequest -Uri $Uri -TimeoutSec 2 -UseBasicParsing
            return $response
        }
        catch {
            Start-Sleep -Milliseconds 400
        }
    } while ([DateTime]::UtcNow -lt $deadline)
    throw "Service did not become healthy within $TimeoutSeconds seconds: $Uri"
}
