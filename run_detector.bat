@echo off
echo Attempting to run anomaly detector...
echo.

REM Try different Python commands
where python >nul 2>&1 && (
    python anomaly_detector.py
    goto :end
)

where py >nul 2>&1 && (
    py anomaly_detector.py
    goto :end
)

REM Try PyCharm venv
if exist "C:\Users\Jaymit\PycharmProjects\pythonProject\.venv\Scripts\python.exe" (
    "C:\Users\Jaymit\PycharmProjects\pythonProject\.venv\Scripts\python.exe" anomaly_detector.py
    goto :end
)

echo ERROR: Python not found!
echo Please install Python from https://www.python.org/downloads/
echo Make sure to check "Add Python to PATH" during installation
pause
exit /b 1

:end
echo.
echo Done! Check detected_anomalies.json for results.
pause
