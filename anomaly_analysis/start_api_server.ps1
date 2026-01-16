# Team Chaos API Server Launcher
# PowerShell script for starting the backend API server

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host " Team Chaos API Server" -ForegroundColor Cyan
Write-Host " Starting Backend Server..." -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Change to backend directory
Set-Location backend

# Check if dependencies are installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow
try {
    python -c "import flask, flask_cors" 2>$null
    if ($LASTEXITCODE -ne 0) {
        throw "Dependencies not installed"
    }
    Write-Host "✓ Dependencies OK" -ForegroundColor Green
}
catch {
    Write-Host "`nInstalling required packages..." -ForegroundColor Yellow
    pip install -r requirements.txt
    Write-Host ""
}

Write-Host "`nStarting API server on http://localhost:5000" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop the server`n" -ForegroundColor Gray

# Start the Flask server
python app.py
