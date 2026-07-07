@echo off
REM ============================================================
REM Jeremy OS - One-click setup and launch (Windows)
REM Double-click this file to install everything and start the app.
REM Safe to run again later - it just launches the app if already set up.
REM ============================================================

setlocal
cd /d "%~dp0"

echo.
echo ===============================================
echo   Jeremy OS - Setup and Launch
echo ===============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found on this system.
    echo Please install Python 3.12+ from https://www.python.org/downloads/
    echo During install, check the box "Add python.exe to PATH".
    echo.
    pause
    exit /b 1
)

if not exist ".venv\" (
    echo [1/3] Creating virtual environment...
    python -m venv .venv
) else (
    echo [1/3] Virtual environment already exists, skipping creation.
)

echo [2/3] Installing / updating dependencies...
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip >nul
pip install -r requirements.txt

echo [3/3] Launching Jeremy OS...
echo.
python main.py

echo.
echo Jeremy OS has closed. Press any key to exit this window.
pause >nul
