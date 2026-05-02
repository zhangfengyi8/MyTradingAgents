Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ports = @(3000, 8001)

function Get-ListeningProcessIds([int]$port) {
  $connections = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
  if (-not $connections) {
    return @()
  }

  return $connections |
    Select-Object -ExpandProperty OwningProcess -Unique |
    Where-Object { $_ -gt 4 }
}

foreach ($port in $ports) {
  $pids = Get-ListeningProcessIds -port $port
  if (-not $pids) {
    Write-Host "[port $port] no listener found." -ForegroundColor Yellow
    continue
  }

  foreach ($processId in $pids) {
    $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
    if ($process) {
      & taskkill.exe /PID $processId /T /F | Out-Null

      if ($LASTEXITCODE -ne 0) {
        Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
      }

      Write-Host "[port $port] stopped PID $processId ($($process.ProcessName))" -ForegroundColor Green
    }
  }
}
