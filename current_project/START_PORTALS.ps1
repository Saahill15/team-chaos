# TESS Server Startup Script
# Run this to start the server

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "  TESS - Team Chaos Attendance System Portal Server" -ForegroundColor White
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

Set-Location "d:\team-chaos\current_project"

Write-Host "🚀 Starting Flask server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "📍 Portal URLs:" -ForegroundColor Cyan
Write-Host "   • MFA Login:      http://localhost:5000/mfa-login.html" -ForegroundColor Gray
Write-Host "   • Student Portal: http://localhost:5000/student-portal.html" -ForegroundColor Gray  
Write-Host "   • Faculty Portal: http://localhost:5000/faculty-portal.html" -ForegroundColor Gray
Write-Host "   • Admin Dashboard: http://localhost:5000/admin-dashboard.html" -ForegroundColor Gray
Write-Host "   • Test Page:      http://localhost:5000/TEST_PORTALS.html" -ForegroundColor Gray
Write-Host ""
Write-Host "⚠️  Keep this window open while using the portals" -ForegroundColor Yellow
Write-Host "⏹️  Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Open test page after a delay
Start-Job -ScriptBlock {
    Start-Sleep -Seconds 8
    Start-Process "http://localhost:5000/TEST_PORTALS.html"
} | Out-Null

# Run server
& "C:\Users\Jaymit\AppData\Local\Programs\Python\Python312\python.exe" app.py
