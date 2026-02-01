@echo off
echo ========================================
echo AI Interview System - GitHub Push Script
echo ========================================
echo.

REM Check if Git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git is not installed or not in PATH
    echo.
    echo Please:
    echo 1. Install Git from https://git-scm.com/download/win
    echo 2. Restart your terminal/PowerShell
    echo 3. Run this script again
    echo.
    pause
    exit /b 1
)

echo Git is installed!
echo.

REM Navigate to project directory
cd /d "%~dp0"

echo Initializing Git repository...
git init

echo.
echo Adding all files...
git add .

echo.
echo Creating commit...
git commit -m "Initial commit: AI Interview Intelligence Platform with production features"

echo.
echo ========================================
echo Next Steps:
echo ========================================
echo.
echo 1. Create a new repository on GitHub:
echo    https://github.com/new
echo.
echo 2. Name it: ai-interview-intelligence-platform
echo.
echo 3. Run these commands (replace YOUR_USERNAME):
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/ai-interview-intelligence-platform.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo ========================================
pause
