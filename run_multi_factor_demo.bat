@echo off
REM Multi-Factor Verification System - Interactive Demo Launcher
REM Runs the interactive demo showcasing all verification scenarios

echo ========================================
echo Multi-Factor Verification System
echo Interactive Demo
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python not found in PATH
    echo Please ensure Python is installed and added to PATH
    echo.
    echo Alternative: Open multi_factor_tester.html in your browser
    echo for web-based testing
    pause
    exit /b 1
)

echo Starting interactive demo...
echo.

python multi_factor_demo.py

if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo Demo encountered an error
    echo ========================================
    echo.
    echo Troubleshooting:
    echo 1. Ensure all required files are present:
    echo    - multi_factor_demo.py
    echo    - multi_factor_verifier.py
    echo    - student_database.py
    echo    - id_card_validator.py
    echo    - fingerprint_validator.py
    echo    - batch_attendance_records.json
    echo.
    echo 2. For browser-based testing, open:
    echo    multi_factor_tester.html
    echo.
)

pause
