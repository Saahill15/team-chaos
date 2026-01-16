# TESS - Fresh Setup Script
# This creates a NEW virtual environment in the project directory

Write-Host "`n" -ForegroundColor Cyan
Write-Host "  TESS FRESH SETUP" -ForegroundColor White -BackgroundColor DarkCyan
Write-Host "`n" -ForegroundColor Cyan

# Check if Python is available
Write-Host "Step 1: Checking for Python..." -ForegroundColor Yellow
try {
    $pythonCmd = Get-Command python -ErrorAction Stop
    $pythonVersion = & python --version 2>&1
    Write-Host "  Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Python not found!" -ForegroundColor Red
    Write-Host "`n  Please install Python first:" -ForegroundColor Yellow
    Write-Host "    1. Run: winget install Python.Python.3.12" -ForegroundColor White
    Write-Host "    2. Or download from: https://www.python.org/downloads/" -ForegroundColor White
    Write-Host "    3. Make sure to check 'Add Python to PATH'" -ForegroundColor White
    Write-Host "`n" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Create new virtual environment
Write-Host "`nStep 2: Creating new virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  Removing old venv..." -ForegroundColor Gray
    Remove-Item -Recurse -Force venv
}

python -m venv venv
if ($LASTEXITCODE -eq 0) {
    Write-Host "  Virtual environment created!" -ForegroundColor Green
} else {
    Write-Host "  ERROR: Failed to create venv" -ForegroundColor Red
    exit 1
}

# Activate virtual environment
Write-Host "`nStep 3: Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Upgrade pip
Write-Host "`nStep 4: Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet

# Install required packages
Write-Host "`nStep 5: Installing required packages..." -ForegroundColor Yellow
Write-Host "  - flask" -ForegroundColor Gray
Write-Host "  - flask-cors" -ForegroundColor Gray
Write-Host "  - pandas" -ForegroundColor Gray
Write-Host "  - python-dotenv" -ForegroundColor Gray

python -m pip install flask flask-cors pandas python-dotenv --quiet

if ($LASTEXITCODE -eq 0) {
    Write-Host "  All packages installed!" -ForegroundColor Green
} else {
    Write-Host "  WARNING: Some packages may have failed" -ForegroundColor Yellow
}

# Success message
Write-Host "`n" -ForegroundColor Green
Write-Host "  SETUP COMPLETE!" -ForegroundColor White -BackgroundColor DarkGreen
Write-Host "`n" -ForegroundColor Green

Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Keep this terminal open" -ForegroundColor White
Write-Host "  2. Run: python app.py" -ForegroundColor White
Write-Host "  3. Open browser: http://localhost:5000" -ForegroundColor White
Write-Host "`nOr just run:" -ForegroundColor Yellow
Write-Host "  python app.py" -ForegroundColor White -BackgroundColor DarkMagenta
Write-Host "`n"
