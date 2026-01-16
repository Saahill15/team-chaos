@echo off
echo.
echo ========================================
echo  Team Chaos API Server
echo  Starting Backend Server...
echo ========================================
echo.

cd backend

REM Check if requirements are installed
echo Checking dependencies...
python -c "import flask, flask_cors" 2>nul
if errorlevel 1 (
    echo.
    echo Installing required packages...
    pip install -r requirements.txt
    echo.
)

echo Starting API server on http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
