Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$rootDir = Split-Path $PSScriptRoot -Parent
$backendDir = Join-Path $rootDir "backend"
$frontendDir = Join-Path $rootDir "frontend"
$pythonExe = "E:\Program Files (x86)\anaconda3\envs\tradingagents64\python.exe"
$backendScript = Join-Path $PSScriptRoot "start-backend.ps1"
$frontendScript = Join-Path $PSScriptRoot "start-frontend.ps1"

if (-not (Test-Path $pythonExe)) {
  throw "Backend Python not found: $pythonExe"
}

if (-not (Test-Path (Join-Path $backendDir ".env"))) {
  Copy-Item -Force (Join-Path $backendDir ".env.example") (Join-Path $backendDir ".env")
}

if (-not (Test-Path (Join-Path $frontendDir ".env.local"))) {
  Copy-Item -Force (Join-Path $frontendDir ".env.example") (Join-Path $frontendDir ".env.local")
}

Write-Host "[cleanup] Stopping old listeners on ports 3000/8001 if they exist..." -ForegroundColor Yellow
& powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "stop-dev.ps1")

Write-Host "[backend] Starting in a new terminal..." -ForegroundColor Cyan
& cmd.exe /c start "MyTradingAgents Backend" powershell -NoExit -ExecutionPolicy Bypass -File "$backendScript"

Write-Host "[frontend] Starting in a new terminal..." -ForegroundColor Cyan
& cmd.exe /c start "MyTradingAgents Frontend" powershell -NoExit -ExecutionPolicy Bypass -File "$frontendScript"

Write-Host ""
Write-Host "Frontend and backend start commands were sent." -ForegroundColor Green
Write-Host "Frontend: http://127.0.0.1:3000"
Write-Host "Backend: http://127.0.0.1:8001"
Write-Host "Backend health: http://127.0.0.1:8001/health"
Write-Host ""
Write-Host "If you need to stop them:"
Write-Host "powershell -ExecutionPolicy Bypass -File .\\scripts\\stop-dev.ps1"
