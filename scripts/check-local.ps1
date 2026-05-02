Set-StrictMode -Version Latest
$ErrorActionPreference = "Continue"

Write-Host "检查本地端口监听状态..." -ForegroundColor Cyan
Get-NetTCPConnection -LocalPort 8001,3000 -State Listen -ErrorAction SilentlyContinue |
  Select-Object LocalPort, OwningProcess, State

Write-Host ""
Write-Host "检查后端健康状态..." -ForegroundColor Cyan
try {
  Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:8001/health" |
    Select-Object StatusCode, Content
} catch {
  Write-Host $_.Exception.Message -ForegroundColor Yellow
}

Write-Host ""
Write-Host "检查前端首页状态..." -ForegroundColor Cyan
try {
  Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:3000/" |
    Select-Object StatusCode
} catch {
  Write-Host $_.Exception.Message -ForegroundColor Yellow
}
