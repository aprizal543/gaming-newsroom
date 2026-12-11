Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')

$backendRoot = Get-ProjectPath 'apps/backend'
Push-Location $backendRoot
try {
    & uv run --locked pytest -q
    if ($LASTEXITCODE -ne 0) { throw "pytest failed with exit code $LASTEXITCODE" }
    & uv run --locked ruff check app tests migrations
    if ($LASTEXITCODE -ne 0) { throw "Ruff failed with exit code $LASTEXITCODE" }

    $auditOutput = & uv audit --locked --output-format json
    if ($LASTEXITCODE -ne 0) { throw "uv audit failed with exit code $LASTEXITCODE" }
    $audit = ($auditOutput -join "`n") | ConvertFrom-Json
    $vulnerabilityCount = [int]$audit.summary.vulnerabilities
    $adverseCount = [int]$audit.summary.adverse_statuses
    Write-Output "Python dependency audit: $($audit.summary.audited_packages) packages; $vulnerabilityCount vulnerabilities; $adverseCount adverse statuses."
    if ($vulnerabilityCount -gt 0 -or $adverseCount -gt 0) { throw 'Python dependency audit found a vulnerability or adverse status.' }
}
finally { Pop-Location }

$workflowPath = Get-ProjectPath 'workflows/foundation/WF-00-system-health-check.json'
$workflow = Get-Content -LiteralPath $workflowPath -Raw | ConvertFrom-Json
$nodeNames = @($workflow.nodes | ForEach-Object { $_.name })
$nodeTypes = @($workflow.nodes | ForEach-Object { $_.type })
if ($nodeNames.Count -ne (@($nodeNames | Select-Object -Unique)).Count) { throw 'WF-00 has duplicate node names.' }
foreach ($nodeType in @('n8n-nodes-base.manualTrigger', 'n8n-nodes-base.httpRequest', 'n8n-nodes-base.set')) {
    if ($nodeTypes -notcontains $nodeType) { throw "WF-00 is missing required node type $nodeType." }
}
if ($nodeTypes -contains 'n8n-nodes-base.code') { throw 'WF-00 must not use a Code node.' }
if ($workflow.PSObject.Properties.Name -contains 'credentials') { throw 'WF-00 must not embed credentials.' }
foreach ($requestName in @('Check Liveness', 'Check Readiness')) {
    $requestNode = $workflow.nodes | Where-Object { $_.name -eq $requestName } | Select-Object -First 1
    if ($requestNode.parameters.method -ne 'GET') { throw "$requestName must use GET." }
    if ($requestNode.parameters.url -notmatch '^http://127\.0\.0\.1:8000/api/v1/health/(live|ready)$') {
        throw "$requestName URL must use the local FastAPI health API."
    }
    if ([int]$requestNode.parameters.options.timeout -gt 10000) { throw "$requestName timeout is not bounded." }
    if (-not $requestNode.retryOnFail -or [int]$requestNode.maxTries -gt 2) { throw "$requestName retry must be bounded to two attempts." }
    if ($requestNode.onError -ne 'continueErrorOutput') { throw "$requestName must report transport errors to its validation node." }
}
foreach ($name in $workflow.connections.PSObject.Properties.Name) {
    if ($nodeNames -notcontains $name) { throw "WF-00 connection source does not exist: $name" }
    foreach ($output in $workflow.connections.$name.main) {
        foreach ($edge in $output) {
            if ($nodeNames -notcontains $edge.node) { throw "WF-00 connection target does not exist: $($edge.node)" }
        }
    }
}
Write-Output 'WF-00 JSON syntax: PASS'
$ignorePaths = @('.env', '.runtime/node/node.exe', 'apps/backend/.venv/pyvenv.cfg', 'infrastructure/n8n/node_modules/.package-lock.json')
foreach ($path in $ignorePaths) {
    & git -C $script:ProjectRoot check-ignore -q -- $path
    if ($LASTEXITCODE -ne 0) { throw "Expected path is not ignored by Git: $path" }
}
Write-Output 'Git ignore coverage for local secrets/runtime/dependencies: PASS'

$secretPattern = '(?i)AIza[0-9A-Za-z_-]{35}|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|postgres(?:ql)?(?:\+[^:/\s]+)?://[^:\s/]+:[^@\s/]{24,}@'
$scanFiles = & rg --files --hidden --no-ignore -g '!.git/**' -g '!**/.runtime/**' -g '!**/.venv/**' -g '!**/node_modules/**' -g '!**/__pycache__/**' -g '!**/.pytest_cache/**' -g '!**/.ruff_cache/**' -g '!**/*.pyc' -g '!**/*lock*' -g '!**/*.sqlite*' -g '!**/*.log' $script:ProjectRoot
$secretFiles = @()
$unreadableFiles = @()
foreach ($relativePath in $scanFiles) {
    $filePath = if ([IO.Path]::IsPathRooted($relativePath)) { $relativePath } else { Join-Path $script:ProjectRoot $relativePath }
    try {
        $content = [IO.File]::ReadAllText($filePath)
        if ([regex]::IsMatch($content, $secretPattern)) { $secretFiles += $relativePath }
    } catch { $unreadableFiles += $relativePath }
}
if ($secretFiles.Count -gt 0) {
    throw "Potential secrets found in these files; values were not printed: $($secretFiles -join ', ')"
}
if ($unreadableFiles.Count -gt 0) { throw "Could not inspect files during secret scan: $($unreadableFiles -join ', ')" }
Write-Output 'Source/configuration secret scan: PASS (no matched credential patterns).'

$gate = Get-Content -LiteralPath (Get-ProjectPath 'infrastructure/n8n/security-gate.json') -Raw | ConvertFrom-Json
if ($gate.execution_allowed) { throw 'Unexpected n8n execution gate state; security review is required before testing.' }
Write-Output 'n8n runtime/integration checks: BLOCKED by recorded security gate; not executed.'
Write-Output 'Automated backend checks completed.'
