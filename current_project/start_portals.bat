@echo off
chcp 65001 > nul
cls
echo.
echo ============================================================
echo   TESS - Starting Portal Server
echo ============================================================
echo.

cd /d "%~dp0"

echo Starting Flask server...
echo.
echo Press Ctrl+C to stop the server
echo.

"C:\Users\Jaymit\AppData\Local\Programs\Python\Python312\python.exe" app.py

pause
