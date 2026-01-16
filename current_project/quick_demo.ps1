# Simple ID Card Validator Demo
# Quick manual testing

Write-Host "`n🎮 ID CARD VALIDATOR - MANUAL DEMO`n" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Gray

function Test-Card {
    param($id, $desc)
    
    Write-Host "`n📱 Testing: $id - $desc" -ForegroundColor Yellow
    Write-Host ("-"*70) -ForegroundColor Gray
    
    $valid = @("A101","A102","A103","A104","A105","A106","A107","A109","A110","A111","A112","A113","A114","A115","A116","A117","A118","A119","A120")
    $suspended = @("A108")
    
    # Step 1: Scan
    Write-Host "   [1/4] QR Scan............ " -NoNewline
    Start-Sleep -Milliseconds 300
    Write-Host "✓" -ForegroundColor Green
    
    # Step 2: Format
    Write-Host "   [2/4] Format Check....... " -NoNewline
    Start-Sleep -Milliseconds 300
    
    if ($id.Length -ne 4 -or -not $id.StartsWith("A") -or $id.Substring(1) -notmatch '^\d{3}$') {
        Write-Host "✗ FAILED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: Invalid format (must be A + 3 digits)" -ForegroundColor Red
        return
    }
    Write-Host "✓" -ForegroundColor Green
    
    # Step 3: Database
    Write-Host "   [3/4] Database Lookup.... " -NoNewline
    Start-Sleep -Milliseconds 300
    
    if ($id -notin $valid -and $id -notin $suspended) {
        Write-Host "✗ NOT FOUND" -ForegroundColor Red
        Write-Host "`n❌ RESULT: Student ID not in database" -ForegroundColor Red
        return
    }
    Write-Host "✓" -ForegroundColor Green
    
    # Step 4: Status
    Write-Host "   [4/4] Status Check....... " -NoNewline
    Start-Sleep -Milliseconds 300
    
    if ($id -in $suspended) {
        Write-Host "✗ SUSPENDED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: Student account suspended" -ForegroundColor Red
        return
    }
    Write-Host "✓" -ForegroundColor Green
    
    # Success!
    Write-Host "`n✅ RESULT: ACCESS GRANTED" -ForegroundColor Green
    Write-Host "   Student ID validated successfully!" -ForegroundColor White
}

# Run predefined test cases
Write-Host "`n🧪 Running Test Scenarios...`n" -ForegroundColor Cyan

Test-Card "A101" "Valid student"
Test-Card "A108" "Suspended student"  
Test-Card "A999" "Non-existent ID"
Test-Card "B101" "Invalid format (wrong prefix)"
Test-Card "A1" "Invalid format (too short)"
Test-Card "A105" "Valid student"

Write-Host "`n" + "="*70 -ForegroundColor Gray
Write-Host "✅ Demo Complete! All test scenarios executed." -ForegroundColor Green
Write-Host "="*70 -ForegroundColor Gray

Write-Host "`n📝 Test Your Own:" -ForegroundColor Yellow
Write-Host "   Valid IDs to try: A101, A102, A105, A110, A120"
Write-Host "   Suspended: A108"
Write-Host "   Invalid: A999, B101, A1`n"
