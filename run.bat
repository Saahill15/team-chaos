@echo off
echo ====================================
echo TESS - Team Chaos Analytics Module
echo Person 5 - Quick Start Script
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo [OK] Python is installed
echo.

REM Navigate to backend directory
cd /d "%~dp0backend"

echo Checking for required packages...
echo.

REM Check if Flask is installed
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing required packages...
    echo This may take a few minutes...
    echo.
    pip install flask flask-cors python-dotenv pandas numpy matplotlib seaborn scikit-learn
    echo.
    echo [OK] Packages installed successfully!
    echo.
) else (
    echo [OK] Required packages are already installed
    echo.
)

echo ====================================
echo What would you like to do?
echo ====================================
echo.
echo 1. Generate Sample Data
echo 2. Run Flask Server
echo 3. Both (Generate Data + Run Server)
echo 4. Exit
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo Generating sample data...
    python src/sample_data.py
    echo.
    echo Done! Check the generated JSON files.
    pause
) else if "%choice%"=="2" (
    echo.
    echo Starting Flask server...
    echo.
    echo Analytics Dashboard will be available at:
    echo http://localhost:5000/analytics
    echo.
    python src/main.py
) else if "%choice%"=="3" (
    echo.
    echo Generating sample data...
    python src/sample_data.py
    echo.
    echo Starting Flask server...
    echo.
    echo Analytics Dashboard will be available at:
    echo http://localhost:5000/analytics
    echo.
    python src/main.py
) else (
    echo Goodbye!
    exit /b 0
)
