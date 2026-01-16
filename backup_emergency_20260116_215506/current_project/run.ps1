# TESS - Complete Application Launcher
# Starts the unified attendance system with all team modules

Write-Host "`n" -NoNewline
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  TESS - Team Chaos Intelligent Attendance System" -ForegroundColor White -BackgroundColor DarkCyan
Write-Host "  Complete Integration - All 5 Team Members" -ForegroundColor White -BackgroundColor DarkCyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "🔍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found! Please install Python 3.8+" -ForegroundColor Red
    Write-Host "   Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    pause
    exit 1
}

# Check required modules
Write-Host "`n📦 Checking required Python packages..." -ForegroundColor Yellow
$requiredPackages = @('flask', 'flask-cors', 'pandas')
$missingPackages = @()

foreach ($package in $requiredPackages) {
    $result = python -c "import $package" 2>&1
    if ($LASTEXITCODE -ne 0) {
        $missingPackages += $package
        Write-Host "   ⚠️  $package not installed" -ForegroundColor Yellow
    } else {
        Write-Host "   ✅ $package" -ForegroundColor Green
    }
}

if ($missingPackages.Count -gt 0) {
    Write-Host "`n📥 Installing missing packages..." -ForegroundColor Yellow
    pip install flask flask-cors pandas python-dotenv
    Write-Host "✅ Packages installed!" -ForegroundColor Green
}

# Display module status
Write-Host "`n" -NoNewline
Write-Host "================================================================" -ForegroundColor Green
Write-Host "  Team Module Status" -ForegroundColor White -BackgroundColor DarkGreen
Write-Host "================================================================" -ForegroundColor Green
Write-Host ""

Write-Host "   Person 1 (Sahil):" -ForegroundColor Cyan -NoNewline
Write-Host "  Facial Recognition     " -ForegroundColor White -NoNewline
if (Test-Path "backend\src\facial_recognition.py") {
    Write-Host "✅" -ForegroundColor Green
} else {
    Write-Host "⚠️ " -ForegroundColor Yellow
}

Write-Host "   Person 2:" -ForegroundColor Cyan -NoNewline
Write-Host "           Database and API        " -ForegroundColor White -NoNewline
if (Test-Path "backend\src\database.py") {
    Write-Host "✅" -ForegroundColor Green
} else {
    Write-Host "⚠️ " -ForegroundColor Yellow
}

Write-Host "   Person 3:" -ForegroundColor Cyan -NoNewline
Write-Host "           ID Card and Fingerprint " -ForegroundColor White -NoNewline
if (Test-Path "backend\multi_factor_verifier.py") {
    Write-Host "✅" -ForegroundColor Green
} else {
    Write-Host "⚠️ " -ForegroundColor Yellow
}

Write-Host "   Person 4:" -ForegroundColor Cyan -NoNewline
Write-Host "           Frontend Dashboard    " -ForegroundColor White -NoNewline
if (Test-Path "frontend\index.html") {
    Write-Host "✅" -ForegroundColor Green
} else {
    Write-Host "⚠️ " -ForegroundColor Yellow
}

Write-Host "   Person 5:" -ForegroundColor Cyan -NoNewline
Write-Host "           Analytics and Reports   " -ForegroundColor White -NoNewline
if (Test-Path "backend\src\analytics.py") {
    Write-Host "✅" -ForegroundColor Green
} else {
    Write-Host "⚠️ " -ForegroundColor Yellow
}

Write-Host ""

# Start application
Write-Host "================================================================" -ForegroundColor Magenta
Write-Host "  Starting TESS Application Server..." -ForegroundColor White -BackgroundColor DarkMagenta
Write-Host "================================================================" -ForegroundColor Magenta
Write-Host ""

Write-Host "🚀 Launching unified application..." -ForegroundColor Yellow
Write-Host ""
Write-Host "   Main Application:  " -ForegroundColor Cyan -NoNewline
Write-Host "http://localhost:5000" -ForegroundColor White
Write-Host "   Student Portal:    " -ForegroundColor Cyan -NoNewline
Write-Host "http://localhost:5000/student" -ForegroundColor White
Write-Host "   Faculty Portal:    " -ForegroundColor Cyan -NoNewline
Write-Host "http://localhost:5000/faculty" -ForegroundColor White
Write-Host "   Analytics:         " -ForegroundColor Cyan -NoNewline
Write-Host "http://localhost:5000/analytics" -ForegroundColor White
Write-Host "   API Health:        " -ForegroundColor Cyan -NoNewline
Write-Host "http://localhost:5000/api/health" -ForegroundColor White
Write-Host ""
Write-Host "================================================================" -ForegroundColor Green
Write-Host "  Press Ctrl+C to stop the server" -ForegroundColor White -BackgroundColor DarkGreen
Write-Host "================================================================" -ForegroundColor Green
Write-Host ""

# Run the application
try {
    python app.py
} catch {
    Write-Host "`n❌ Error starting application: $_" -ForegroundColor Red
    Write-Host "`nTroubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Make sure all required files are present" -ForegroundColor White
    Write-Host "2. Check if port 5000 is already in use" -ForegroundColor White
    Write-Host "3. Try: python backend/src/main.py" -ForegroundColor White
}

Write-Host "`nPress any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
