@echo off
title TESS Server - Keep This Window Open
color 0A
cls

echo.
echo ============================================================
echo   TESS PORTAL SERVER
echo ============================================================
echo.
echo   The server will start in a moment...
echo.
echo   Portal URLs:
echo     http://localhost:5000/mfa-login.html
echo     http://localhost:5000/student-portal.html
echo     http://localhost:5000/faculty-portal.html
echo     http://localhost:5000/admin-dashboard.html
echo.
echo   WARNING: DO NOT CLOSE THIS WINDOW!
echo   Press Ctrl+C to stop the server
echo.
echo ============================================================
echo.

cd /d "%~dp0"

"C:\Users\Jaymit\AppData\Local\Programs\Python\Python312\python.exe" app.py

echo.
echo Server stopped.
pause
