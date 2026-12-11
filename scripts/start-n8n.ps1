param([int] $StartupTimeoutSeconds = 30)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

$gatePath = Get-ProjectPath 'infrastructure/n8n/security-gate.json'
$gate = Get-Content -LiteralPath $gatePath -Raw | ConvertFrom-Json
if ($gate.status -ne 'PASS' -or -not $gate.installation_allowed -or -not $gate.execution_allowed) {
    throw "n8n startup blocked by security gate ($($gate.status)): $($gate.reason)"
}
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')

$n8nRoot = Get-ProjectPath 'infrastructure/n8n'
$n8nPackage = Get-Content -LiteralPath (Join-Path $n8nRoot 'package.json') -Raw | ConvertFrom-Json
$n8nPath = Join-Path $n8nRoot 'node_modules/n8n/bin/n8n'
$nodePath = Join-Path $script:RuntimeRoot 'node/node.exe'
if (-not (Test-Path -LiteralPath $n8nPath -PathType Leaf)) { throw 'Pinned local n8n package is not installed.' }
if (-not (Test-Path -LiteralPath $nodePath -PathType Leaf)) { throw 'Project-local Node.js runtime is missing.' }
if ($n8nPackage.dependencies.n8n -notmatch '^\d+\.\d+\.\d+$') { throw 'n8n dependency must be exact-pinned.' }
$n8nListeners = @(Get-ListeningConnections 5678)
if ($n8nListeners.Count -gt 0) {
    $state = Get-ProjectState 'n8n'
    if ($null -ne $state -and (Test-OwnedService 'n8n' $nodePath 'n8n[/\\]bin[/\\]n8n')) {
        Wait-HttpEndpoint 'http://127.0.0.1:5678/healthz' $StartupTimeoutSeconds | Out-Null
        Write-Output "n8n $($n8nPackage.dependencies.n8n) is already running as a project-owned process."
        exit 0
    }
    Assert-PortAvailable 5678
}

$n8nDataRoot = Get-ProjectPath '.runtime/n8n'
New-Item -ItemType Directory -Path $n8nDataRoot -Force | Out-Null
$keyPath = Join-Path $n8nDataRoot 'encryption.key'
if (-not (Test-Path -LiteralPath $keyPath -PathType Leaf)) {
    $bytes = New-Object byte[] 32
    $random = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $random.GetBytes($bytes) } finally { $random.Dispose() }
    [IO.File]::WriteAllText($keyPath, [Convert]::ToBase64String($bytes))
}
$encryptionKey = [IO.File]::ReadAllText($keyPath).Trim()
if ($encryptionKey.Length -lt 40) { throw 'Stored n8n encryption key is invalid.' }

$env:N8N_HOST = '127.0.0.1'
$env:N8N_LISTEN_ADDRESS = '127.0.0.1'
$env:N8N_PORT = '5678'
$env:N8N_USER_FOLDER = $n8nDataRoot
$env:N8N_ENCRYPTION_KEY = $encryptionKey
$env:DB_TYPE = 'sqlite'
$env:GENERIC_TIMEZONE = 'Asia/Jakarta'
$env:N8N_COMMUNITY_PACKAGES_ENABLED = 'false'
$env:N8N_TEMPLATES_ENABLED = 'false'
$env:N8N_PERSONALIZATION_ENABLED = 'false'
$env:EXECUTIONS_DATA_PRUNE = 'true'
$env:EXECUTIONS_DATA_MAX_AGE = '168'
$env:EXECUTIONS_DATA_PRUNE_MAX_COUNT = '1000'

New-Item -ItemType Directory -Path $script:LogRoot -Force | Out-Null
$process = Start-Process -FilePath $nodePath `
    -ArgumentList @($n8nPath, 'start') -WorkingDirectory $n8nRoot -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $script:LogRoot 'n8n.stdout.log') `
    -RedirectStandardError (Join-Path $script:LogRoot 'n8n.stderr.log')
$startedAt = (Get-Process -Id $process.Id).StartTime.ToUniversalTime().ToString('o')
Set-ProjectState 'n8n' ([ordered]@{
    service = 'n8n'
    project_root = $script:ProjectRoot
    process_id = $process.Id
    executable = [IO.Path]::GetFullPath($nodePath)
    started_at_utc = $startedAt
    bind_address = '127.0.0.1'
    port = 5678
    version = $n8nPackage.dependencies.n8n
})
try {
    Wait-HttpEndpoint 'http://127.0.0.1:5678/healthz' $StartupTimeoutSeconds | Out-Null
    Write-Output "n8n $($n8nPackage.dependencies.n8n) started on http://127.0.0.1:5678 (PID $($process.Id))."
}
catch {
    if (Test-OwnedService 'n8n' $nodePath 'n8n[/\\]bin[/\\]n8n') {
        Stop-Process -Id $process.Id -Force
    }
    Remove-ProjectState 'n8n'
    throw
}
