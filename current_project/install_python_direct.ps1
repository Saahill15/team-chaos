# Direct Python Installer Script
# Downloads and installs Python automatically

Write-Host "`n" -ForegroundColor Cyan
Write-Host "  PYTHON DIRECT INSTALLER" -ForegroundColor White -BackgroundColor DarkCyan
Write-Host "`n" -ForegroundColor Cyan

$pythonVersion = "3.12.1"
$installerUrl = "https://www.python.org/ftp/python/3.12.1/python-3.12.1-amd64.exe"
$installerPath = "$env:TEMP\python_installer.exe"

Write-Host "Step 1: Downloading Python $pythonVersion..." -ForegroundColor Yellow
Write-Host "  This may take a minute..." -ForegroundColor Gray

try {
    # Download Python installer
    Invoke-WebRequest -Uri $installerUrl -OutFile $installerPath -UseBasicParsing
    Write-Host "  Download complete!" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Download failed!" -ForegroundColor Red
    Write-Host "  $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "`n  Please download manually from:" -ForegroundColor Yellow
    Write-Host "  https://www.python.org/downloads/" -ForegroundColor White
    Read-Host "`nPress Enter to exit"
    exit 1
}

Write-Host "`nStep 2: Installing Python..." -ForegroundColor Yellow
Write-Host "  IMPORTANT: This will install Python with PATH enabled" -ForegroundColor Cyan

# Install Python silently with PATH
$installArgs = "/quiet InstallAllUsers=0 PrependPath=1 Include_test=0"

try {
    Start-Process -FilePath $installerPath -ArgumentList $installArgs -Wait -NoNewWindow
    Write-Host "  Installation complete!" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Installation failed!" -ForegroundColor Red
    Write-Host "  $($_.Exception.Message)" -ForegroundColor Red
    Read-Host "`nPress Enter to exit"
    exit 1
}

# Clean up installer
Remove-Item $installerPath -Force

Write-Host "`n" -ForegroundColor Green
Write-Host "  PYTHON INSTALLED SUCCESSFULLY!" -ForegroundColor White -BackgroundColor DarkGreen
Write-Host "`n" -ForegroundColor Green

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Close this terminal" -ForegroundColor White
Write-Host "  2. Open a NEW terminal" -ForegroundColor White
Write-Host "  3. Navigate to: cd d:\team-chaos" -ForegroundColor White
Write-Host "  4. Run: python app.py" -ForegroundColor White

Write-Host "`n  You must restart the terminal for Python to work!" -ForegroundColor Red
Write-Host "`n"

Read-Host "Press Enter to close"
