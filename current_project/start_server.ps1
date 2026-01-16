# TESS Portal Server Launcher
$ErrorActionPreference = "Stop"

$env:PYTHONIOENCODING = "utf-8"
$env:FLASK_APP = "app.py"
$env:FLASK_ENV = "development"

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  TESS Portal Server" -ForegroundColor White
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting server... Please wait" -ForegroundColor Yellow
Write-Host ""

Set-Location "d:\team-chaos\current_project"

# Start server
& "C:\Users\Jaymit\AppData\Local\Programs\Python\Python312\python.exe" app.py

Write-Host ""
Write-Host "Server stopped." -ForegroundColor Yellow
Read-Host "Press Enter to exit"
