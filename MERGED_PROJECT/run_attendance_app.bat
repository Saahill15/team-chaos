@echo off
REM Run Desktop Attendance Application

cd /d "%~dp0"

echo ==================================
echo   STARTING ATTENDANCE APP
echo ==================================

python attendance_app.py
pause
