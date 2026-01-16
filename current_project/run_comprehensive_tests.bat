@echo off
echo ============================================================
echo   ID CARD VALIDATOR - COMPREHENSIVE TEST SUITE
echo ============================================================
echo.

python test_id_card_comprehensive.py

if errorlevel 1 (
    echo.
    echo ERROR: Python failed to run!
    echo Please ensure Python is installed and in PATH
    pause
    exit /b 1
)

pause
