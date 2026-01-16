@echo off
title ID Card Validator - Interactive Tester
color 0A

echo.
echo ============================================================
echo   ID CARD VALIDATOR - INTERACTIVE TESTING
echo ============================================================
echo.
echo This will stay open so you can test multiple student IDs!
echo.
echo Starting interactive tester...
echo.

python interactive_tester.py

if errorlevel 1 (
    echo.
    echo ============================================================
    echo ERROR: Could not run Python script
    echo ============================================================
    echo.
    echo Possible issues:
    echo   1. Python is not installed
    echo   2. Python is not in your PATH
    echo   3. Script has errors
    echo.
    echo Please install Python and try again.
    echo Visit: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo.
echo Testing complete!
pause
