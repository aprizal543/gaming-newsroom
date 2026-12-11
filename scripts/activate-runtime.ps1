[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$runtimeRoot = Join-Path $projectRoot '.runtime'
$nodeDirectory = Join-Path $runtimeRoot 'node'
$nodeExecutable = Join-Path $nodeDirectory 'node.exe'
$npmCommand = Join-Path $nodeDirectory 'npm.cmd'

if (-not (Test-Path -LiteralPath $nodeExecutable -PathType Leaf)) {
    throw "Project-local Node.js was not found at $nodeExecutable. Complete M0-C first."
}
if (-not (Test-Path -LiteralPath $npmCommand -PathType Leaf)) {
    throw "Project-local npm was not found at $npmCommand. Complete M0-C first."
}

$resolvedNodeDirectory = (Resolve-Path -LiteralPath $nodeDirectory).Path.TrimEnd('\')
$pathEntries = @($env:PATH -split [IO.Path]::PathSeparator)
$alreadyActivated = @(
    $pathEntries | Where-Object {
        $_.TrimEnd('\').Equals($resolvedNodeDirectory, [StringComparison]::OrdinalIgnoreCase)
    }
).Count -gt 0
if (-not $alreadyActivated) {
    $env:PATH = "$resolvedNodeDirectory$([IO.Path]::PathSeparator)$env:PATH"
}

$npmCache = Join-Path $runtimeRoot 'cache\npm'
$uvCache = Join-Path $runtimeRoot 'cache\uv'
$temporaryDirectory = Join-Path $runtimeRoot 'temp'
foreach ($directory in @($npmCache, $uvCache, $temporaryDirectory)) {
    New-Item -ItemType Directory -Force -Path $directory | Out-Null
}

# These variables affect only this PowerShell process and its children.
$env:NPM_CONFIG_CACHE = $npmCache
$env:UV_CACHE_DIR = $uvCache
$env:TEMP = $temporaryDirectory
$env:TMP = $temporaryDirectory

Write-Output "Project runtime active: $resolvedNodeDirectory"
Write-Output "Node.js: $(& $nodeExecutable --version)"
Write-Output "npm cache: $npmCache"
Write-Output "uv cache: $uvCache"
Write-Output "Temporary files: $temporaryDirectory"
