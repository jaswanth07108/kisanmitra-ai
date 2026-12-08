# KisanMitra AI One-Command Launcher (Windows PowerShell)
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Starting KisanMitra AI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root\backend'; python -m uvicorn app.main:app --reload --port 8000"

Write-Host "Starting KisanMitra AI Frontend on http://127.0.0.1:5173 ..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$Root\frontend'; npm run dev"
