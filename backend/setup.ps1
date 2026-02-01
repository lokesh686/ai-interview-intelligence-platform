# AI Interview System - Setup Script
# Run this in PowerShell to set up and start the application

Write-Host "================================" -ForegroundColor Cyan
Write-Host "AI Interview System - Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path ".\app\main.py")) {
    Write-Host "ERROR: Please run this script from the backend directory" -ForegroundColor Red
    Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow
    Write-Host "Expected: ...\ai-interview-system\backend" -ForegroundColor Yellow
    exit 1
}

Write-Host "[1/4] Installing dependencies..." -ForegroundColor Green
python -m pip install -r requirements.txt --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    exit 1
}

Write-Host "[2/4] Checking environment configuration..." -ForegroundColor Green
if (-not (Test-Path ".env")) {
    Write-Host "  Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "  IMPORTANT: Edit .env and add your OPENAI_API_KEY!" -ForegroundColor Red
    Write-Host "  File location: $(Get-Location)\.env" -ForegroundColor Yellow
}

Write-Host "[3/4] Initializing database..." -ForegroundColor Green
python -c "from app.database import init_db; init_db(); print('Database initialized')"

Write-Host "[4/4] Starting server..." -ForegroundColor Green
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Server starting on http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:8000/app" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
