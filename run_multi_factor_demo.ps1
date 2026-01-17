what # Multi-Factor Verification Demo Script
# Interactive demo showcasing all verification scenarios
# PowerShell version for better Windows compatibility

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Multi-Factor Verification System" -ForegroundColor Cyan
Write-Host "Interactive Demo" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if Python files exist
$requiredFiles = @(
    "multi_factor_demo.py",
    "multi_factor_verifier.py",you
    "student_database.py",
    "id_card_validator.py",
    "fingerprint_validator.py",
    "batch_attendance_records.json"
)

$missingFiles = @()
foreach ($file in $requiredFiles) {
    if (-not (Test-Path $file)) {
        $missingFiles += $file
    }
}

if ($missingFiles.Count -gt 0) {
    Write-Host "Error: Missing required files:" -ForegroundColor Red
    foreach ($file in $missingFiles) {
        Write-Host "  - $file" -ForegroundColor Yellow
    }
    Write-Host "`nPlease ensure all files are present in the current directory.`n" -ForegroundColor Yellow
    Write-Host "Alternative: Open multi_factor_tester.html in your browser" -ForegroundColor Green
    Write-Host "for web-based testing (no Python required)`n" -ForegroundColor Green
    pause
    exit 1
}

Write-Host "All required files found. Starting demo...`n" -ForegroundColor Green

# Try to run with Python
try {
    python multi_factor_demo.py
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`n========================================" -ForegroundColor Yellow
        Write-Host "Demo completed with errors" -ForegroundColor Yellow
        Write-Host "========================================`n" -ForegroundColor Yellow
    }
}
catch {
    Write-Host "`nError running demo: $_" -ForegroundColor Red
    Write-Host "`nTroubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Ensure Python is installed and in PATH" -ForegroundColor White
    Write-Host "2. Try running: python --version" -ForegroundColor White
    Write-Host "3. Alternative: Open multi_factor_tester.html in browser`n" -ForegroundColor White
}

Write-Host "`nPress any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
