@echo off
REM ============================================================
REM Jeremy OS - One-click GitHub push (Windows)
REM Run this once you've created an empty repo on github.com.
REM It will init git (if needed), commit everything, and push.
REM ============================================================

setlocal
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Git was not found on this system.
    echo Install it from https://git-scm.com/downloads and re-run this script.
    pause
    exit /b 1
)

if not exist ".git\" (
    echo Initializing git repository...
    git init
    git branch -M main
) else (
    echo Git repository already initialized.
)

echo.
set /p REPO_URL="Paste your GitHub repo URL (e.g. https://github.com/you/JeremyOS.git): "

git remote remove origin >nul 2>nul
git remote add origin "%REPO_URL%"

git add .
git commit -m "Jeremy OS update" || echo (Nothing new to commit)
git push -u origin main

echo.
echo Done. Your code is on GitHub.
pause
