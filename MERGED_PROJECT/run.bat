@echo off
REM Team Chaos - Unified System Startup Script (Windows)

echo ============================================
echo   Team Chaos - Unified Attendance System
echo   Starting Server...
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.9 or higher.
    pause
    exit /b 1
)

echo Python found!

REM Check if virtual environment exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo.
echo ============================================
echo   Starting Flask Application
echo ============================================
echo.

REM Run the application
python app.py

pause
