# AI Interview System - GitHub Push Script
# Run this in PowerShell after installing Git

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI Interview System - GitHub Push" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Git is installed
try {
    $gitVersion = git --version 2>&1
    Write-Host "✅ Git is installed: $gitVersion" -ForegroundColor Green
}
catch {
    Write-Host "❌ ERROR: Git is not installed or not in PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please:" -ForegroundColor Yellow
    Write-Host "1. Install Git from https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "2. Restart PowerShell" -ForegroundColor Yellow
    Write-Host "3. Run this script again" -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""

# Navigate to script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

Write-Host "[1/5] Initializing Git repository..." -ForegroundColor Green
git init

Write-Host ""
Write-Host "[2/5] Adding all files..." -ForegroundColor Green
git add .

Write-Host ""
Write-Host "[3/5] Creating commit..." -ForegroundColor Green
git commit -m "Initial commit: AI Interview Intelligence Platform with production features"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ Local Git setup complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Create a new repository on GitHub:" -ForegroundColor White
Write-Host "   https://github.com/new" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Name it: ai-interview-intelligence-platform" -ForegroundColor White
Write-Host ""
Write-Host "3. Run these commands (replace YOUR_USERNAME):" -ForegroundColor White
Write-Host ""
Write-Host "   git remote add origin https://github.com/YOUR_USERNAME/ai-interview-intelligence-platform.git" -ForegroundColor Cyan
Write-Host "   git branch -M main" -ForegroundColor Cyan
Write-Host "   git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

Read-Host "Press Enter to exit"
