@echo off
echo ============================================================
echo   ID CARD VALIDATOR - DEMO
echo ============================================================
echo.

python id_card_validator.py

if errorlevel 1 (
    echo.
    echo ERROR: Python failed to run!
    echo Please ensure Python is installed and in PATH
    pause
    exit /b 1
)

pause
