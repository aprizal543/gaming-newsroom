Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')
. (Join-Path $PSScriptRoot 'activate-runtime.ps1')

$backendRoot = Get-ProjectPath 'apps/backend'
Push-Location $backendRoot
try {
    & uv run --frozen pytest -q
    if ($LASTEXITCODE -ne 0) { throw "pytest failed with exit code $LASTEXITCODE" }
    & uv run --frozen ruff check app tests migrations
    if ($LASTEXITCODE -ne 0) { throw "Ruff failed with exit code $LASTEXITCODE" }
    $auditOutput = & uv audit --locked --output-format json
    if ($LASTEXITCODE -ne 0) { throw "Python dependency audit failed with exit code $LASTEXITCODE" }
    $audit = ($auditOutput -join "`n") | ConvertFrom-Json
    if ([int]$audit.summary.vulnerabilities -gt 0 -or [int]$audit.summary.adverse_statuses -gt 0) {
        throw 'Python dependency audit found vulnerabilities or adverse statuses.'
    }
    Write-Output "Python dependency audit: $($audit.summary.audited_packages) audited; 0 vulnerabilities; 0 adverse statuses."
}
finally { Pop-Location }

$dashboardRoot = Get-ProjectPath 'apps/dashboard'
Push-Location $dashboardRoot
try {
    foreach ($scriptName in @('typecheck', 'test', 'build')) {
        & pnpm $scriptName
        if ($LASTEXITCODE -ne 0) { throw "Dashboard $scriptName failed with exit code $LASTEXITCODE" }
    }
    $auditOutput = & pnpm audit --json
    if ($LASTEXITCODE -ne 0) { throw "Dashboard dependency audit failed with exit code $LASTEXITCODE" }
    $audit = ($auditOutput -join "`n") | ConvertFrom-Json
    $vulnerabilities = $audit.metadata.vulnerabilities
    if ([int]$vulnerabilities.high -gt 0 -or [int]$vulnerabilities.critical -gt 0) {
        throw 'Dashboard dependency audit found high or critical advisories.'
    }
    Write-Output "Frontend dependency audit: $($audit.metadata.totalDependencies) packages; $($vulnerabilities.high) high; $($vulnerabilities.critical) critical."
    $browserPath = Get-ProjectPath '.runtime/playwright-browsers'
    if (Test-Path -LiteralPath $browserPath -PathType Container) {
        $env:PLAYWRIGHT_BROWSERS_PATH = $browserPath
        & pnpm e2e
        if ($LASTEXITCODE -ne 0) { throw "Playwright e2e failed with exit code $LASTEXITCODE" }
    } else { Write-Warning 'Playwright browser runtime is absent; browser checks are BLOCKED.' }
}
finally { Pop-Location }

$workflowPath = Get-ProjectPath 'workflows/foundation/WF-00-system-health-check.json'
$null = Get-Content -LiteralPath $workflowPath -Raw | ConvertFrom-Json
Write-Output 'Historical n8n WF-00 JSON syntax: PASS (not executed).'
$gate = Get-Content -LiteralPath (Get-ProjectPath 'infrastructure/automation/security-gate.json') -Raw | ConvertFrom-Json
if ($gate.installation_allowed -or $gate.execution_allowed) { throw 'APScheduler security gate unexpectedly allows installation or execution.' }
Write-Output "APScheduler runtime checks: BLOCKED by $($gate.finding.id); package not installed or executed."

$ignorePaths = @(
    '.env', '.runtime/node/node.exe', '.runtime/playwright-browsers/chromium_headless_shell-1259/chrome-headless-shell.exe',
    'apps/backend/.venv/pyvenv.cfg', 'apps/dashboard/node_modules/.modules.yaml'
)
foreach ($path in $ignorePaths) {
    & git -C $script:ProjectRoot check-ignore -q -- $path
    if ($LASTEXITCODE -ne 0) { throw "Expected local secret/runtime/dependency path is not ignored: $path" }
}
Write-Output 'Git ignore coverage for secrets, runtime, browser and dependencies: PASS'

$secretPattern = '(?i)AIza[0-9A-Za-z_-]{35}|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|postgres(?:ql)?(?:\+[^:/\s]+)?://[^:\s/]+:[^@\s/]{24,}@'
$scanFiles = & rg --files --hidden --no-ignore -g '!.git/**' -g '!**/.runtime/**' -g '!**/.venv/**' -g '!**/node_modules/**' -g '!**/__pycache__/**' -g '!**/.pytest_cache/**' -g '!**/.ruff_cache/**' -g '!**/*.pyc' -g '!**/*lock*' -g '!**/*.sqlite*' -g '!**/*.log' -g '!**/*.png' -g '!**/*.zip' $script:ProjectRoot
$secretFiles = @()
foreach ($relativePath in $scanFiles) {
    $filePath = if ([IO.Path]::IsPathRooted($relativePath)) { $relativePath } else { Join-Path $script:ProjectRoot $relativePath }
    try {
        if ([regex]::IsMatch([IO.File]::ReadAllText($filePath), $secretPattern)) { $secretFiles += $relativePath }
    } catch { throw "Could not inspect a candidate source file: $relativePath" }
}
if ($secretFiles.Count -gt 0) { throw "Potential secrets found; values were not printed: $($secretFiles -join ', ')" }
Write-Output 'Source/configuration secret scan: PASS.'
Write-Output 'No n8n, Prefect or APScheduler process was started by this script.'
