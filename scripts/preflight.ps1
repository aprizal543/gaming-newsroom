Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '_common.ps1')

Write-Output "Project: $script:ProjectRoot"
Write-Output "OS: $((Get-CimInstance Win32_OperatingSystem).Caption)"
Write-Output "Architecture: $env:PROCESSOR_ARCHITECTURE"
Write-Output "Git: $(git --version)"
Write-Output "Python: $(python --version 2>&1)"
Write-Output "uv: $(uv --version)"
Write-Output "Global Node: $(node --version)"
Write-Output "Global npm: $(npm --version)"
Write-Output "pnpm: $(pnpm --version)"

$memory = Get-CimInstance Win32_OperatingSystem
$freeRamGiB = [Math]::Round($memory.FreePhysicalMemory / 1MB, 2)
Write-Output "Free RAM: $freeRamGiB GiB"
foreach ($driveLetter in @('C', 'D')) {
    $drive = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID = '${driveLetter}:'"
    $freeGiB = [Math]::Round($drive.FreeSpace / 1GB, 2)
    $minimum = if ($driveLetter -eq 'C') { 3 } else { 8 }
    $result = if ($freeGiB -ge $minimum) { 'PASS' } else { 'FAIL' }
    Write-Output "Drive ${driveLetter}: $freeGiB GiB free; minimum $minimum GiB: $result"
}

foreach ($port in @(4200, 4173, 5173, 8000, 5432, 5433, 5678)) {
    $listeners = @(Get-ListeningConnections $port)
    if ($listeners.Count -eq 0) { Write-Output "Port ${port}: FREE" }
    else {
        $owners = ($listeners | Select-Object -ExpandProperty OwningProcess -Unique) -join ', '
        Write-Output "Port ${port}: LISTENING (PID $owners)"
    }
}

$pgService = Get-CimInstance Win32_Service -Filter "Name = 'postgresql-x64-17'" -ErrorAction SilentlyContinue
if ($null -eq $pgService) { Write-Output 'PostgreSQL service postgresql-x64-17: NOT FOUND' }
else { Write-Output "PostgreSQL service: $($pgService.State); executable: $($pgService.PathName)" }
$pgBin = 'D:\Program Files\PostgreSQL\17\bin'
foreach ($exe in @('psql.exe', 'pg_isready.exe')) {
    $path = Join-Path $pgBin $exe
    if (Test-Path -LiteralPath $path) { Write-Output "PostgreSQL tool: $path" }
    else { Write-Output "PostgreSQL tool missing: $path" }
}
if (Test-Path -LiteralPath (Join-Path $pgBin 'pg_isready.exe')) {
    & (Join-Path $pgBin 'pg_isready.exe') --host=127.0.0.1 --port=5432 --timeout=3
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL loopback readiness check failed.' }
}

$n8nGlobal = Get-Command n8n -ErrorAction SilentlyContinue
Write-Output "Global n8n command: $(if ($null -eq $n8nGlobal) { 'NOT FOUND' } else { $n8nGlobal.Source })"
Write-Output 'Preflight completed without changing system configuration.'
