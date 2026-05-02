Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$backendDir = Join-Path $PSScriptRoot "..\\backend"
$pythonExe = "E:\\Program Files (x86)\\anaconda3\\envs\\tradingagents64\\python.exe"
Set-Location $backendDir

function Get-ListeningProcessIds {
  $connections = Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue
  if (-not $connections) {
    return @()
  }

  $processIds = $connections |
    Select-Object -ExpandProperty OwningProcess -Unique |
    Where-Object { $_ -gt 4 }

  $liveProcessIds = @()
  foreach ($processId in $processIds) {
    if (Get-Process -Id $processId -ErrorAction SilentlyContinue) {
      $liveProcessIds += $processId
    }
  }

  return $liveProcessIds | Sort-Object -Unique
}

function Stop-ProcessTree([int]$processId) {
  $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
  if (-not $process) {
    return
  }

  Write-Host "[backend] Stopping old process on port 8001: PID $processId ($($process.ProcessName))..." -ForegroundColor Yellow
  & taskkill.exe /PID $processId /T /F *> $null

  if ($LASTEXITCODE -ne 0) {
    Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
  }
}

$existingProcessIds = Get-ListeningProcessIds
foreach ($processId in $existingProcessIds) {
  Stop-ProcessTree -processId $processId
}

for ($attempt = 0; $attempt -lt 20; $attempt++) {
  $remainingProcessIds = Get-ListeningProcessIds
  if (-not $remainingProcessIds) {
    break
  }

  foreach ($processId in $remainingProcessIds) {
    Stop-ProcessTree -processId $processId
  }

  Start-Sleep -Milliseconds 500
}

$remainingProcessIds = Get-ListeningProcessIds
if ($remainingProcessIds) {
  throw "Port 8001 is still in use, backend cannot start. Current PID(s): $($remainingProcessIds -join ', ')"
}

if (-not (Test-Path ".env")) {
  Copy-Item -Force ".env.example" ".env"
}

if (-not (Test-Path $pythonExe)) {
  throw "Backend Python interpreter not found: $pythonExe"
}

Write-Host "[backend] Starting backend with TradingAgents 64-bit Python..." -ForegroundColor Cyan
& $pythonExe -m alembic upgrade head
& $pythonExe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
