param([int] $StartupTimeoutSeconds = 20)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')

$dashboardRoot = Get-ProjectPath 'apps/dashboard'
$nodePath = Get-ProjectPath '.runtime/node/node.exe'
$vitePath = Join-Path $dashboardRoot 'node_modules/vite/bin/vite.js'
if (-not (Test-Path -LiteralPath $vitePath -PathType Leaf)) {
    throw 'Dashboard dependencies are missing. Run pnpm install --frozen-lockfile in apps/dashboard.'
}

$listeners = @(Get-ListeningConnections 5173)
if ($listeners.Count -gt 0) {
    $state = Get-ProjectState 'dashboard'
    if ($null -ne $state -and (Test-OwnedService 'dashboard' $nodePath 'vite[/\\]bin[/\\]vite\.js.*--host 127\.0\.0\.1.*--port 5173')) {
        Wait-HttpEndpoint 'http://127.0.0.1:5173' $StartupTimeoutSeconds | Out-Null
        Write-Output 'Dashboard is already running as a project-owned loopback process.'
        exit 0
    }
    Assert-PortAvailable 5173
}

New-Item -ItemType Directory -Path $script:LogRoot -Force | Out-Null
$stdoutPath = Join-Path $script:LogRoot 'dashboard.stdout.log'
$stderrPath = Join-Path $script:LogRoot 'dashboard.stderr.log'
$process = Start-Process -FilePath $nodePath `
    -ArgumentList @($vitePath, '--host', '127.0.0.1', '--port', '5173', '--strictPort') `
    -WorkingDirectory $dashboardRoot -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput $stdoutPath -RedirectStandardError $stderrPath
$startedAt = (Get-Process -Id $process.Id).StartTime.ToUniversalTime().ToString('o')
Set-ProjectState 'dashboard' ([ordered]@{
    service = 'dashboard'
    project_root = $script:ProjectRoot
    process_id = $process.Id
    executable = [IO.Path]::GetFullPath($nodePath)
    started_at_utc = $startedAt
    bind_address = '127.0.0.1'
    port = 5173
})

try {
    Wait-HttpEndpoint 'http://127.0.0.1:5173' $StartupTimeoutSeconds | Out-Null
    $listener = @(Get-ListeningConnections 5173 | Where-Object {
        $_.LocalAddress -eq '127.0.0.1' -and [int]$_.OwningProcess -eq $process.Id
    })
    if ($listener.Count -eq 0) { throw 'Could not verify project-owned dashboard loopback listener.' }
    Write-Output "Dashboard started on http://127.0.0.1:5173 (PID $($process.Id))."
}
catch {
    $current = Get-ProcessCommandLine $process.Id
    if ($null -ne $current -and (Test-OwnedService 'dashboard' $nodePath 'vite[/\\]bin[/\\]vite\.js.*--host 127\.0\.0\.1.*--port 5173')) {
        Stop-Process -Id $process.Id -Force
    }
    Remove-ProjectState 'dashboard'
    throw
}
