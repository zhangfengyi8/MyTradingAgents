Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$frontendDir = Join-Path $PSScriptRoot "..\\frontend"
Set-Location $frontendDir

if (-not (Test-Path ".env.local")) {
  Copy-Item -Force ".env.example" ".env.local"
}

Write-Host "[frontend] 使用 pnpm 启动前端..." -ForegroundColor Cyan
pnpm run dev -- --hostname 127.0.0.1 --port 3000
