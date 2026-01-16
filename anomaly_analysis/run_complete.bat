@echo off
REM TESS - Complete Application Launcher (Windows)
REM Starts the unified attendance system

echo.
echo ================================================================
echo   TESS - Team Chaos Intelligent Attendance System
echo   Complete Integration - All 5 Team Members
echo ================================================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python found

echo.
echo Checking required packages...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install flask flask-cors pandas python-dotenv
)

echo.
echo ================================================================
echo   Starting TESS Application Server...
echo ================================================================
echo.
echo   Main Application:  http://localhost:5000
echo   Student Portal:    http://localhost:5000/student
echo   Faculty Portal:    http://localhost:5000/faculty
echo   Analytics:         http://localhost:5000/analytics
echo.
echo ================================================================
echo   Press Ctrl+C to stop the server
echo ================================================================
echo.

python app.py

pause
