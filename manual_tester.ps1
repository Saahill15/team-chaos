# Interactive ID Card Validator Tester
# Run this in PowerShell to manually test different scenarios

Write-Host "`n🎮 INTERACTIVE ID CARD VALIDATOR TESTER`n" -ForegroundColor Cyan
Write-Host "="*70 -ForegroundColor Gray

# Student Database (matching Python code)
$students = @{
    "A101" = @{name="Alice Johnson"; dept="CSE"; year=3; status="active"}
    "A102" = @{name="Bob Smith"; dept="CSE"; year=3; status="active"}
    "A103" = @{name="Charlie Brown"; dept="ECE"; year=2; status="active"}
    "A104" = @{name="Diana Prince"; dept="CSE"; year=4; status="active"}
    "A105" = @{name="Eve Taylor"; dept="ME"; year=3; status="active"}
    "A106" = @{name="Frank Miller"; dept="CSE"; year=2; status="active"}
    "A107" = @{name="Grace Lee"; dept="CSE"; year=3; status="active"}
    "A108" = @{name="Henry Davis"; dept="IT"; year=4; status="suspended"}
    "A109" = @{name="Ivy Chen"; dept="CSE"; year=2; status="active"}
    "A110" = @{name="Jack Wilson"; dept="CSE"; year=3; status="active"}
    "A111" = @{name="Kate Moore"; dept="ECE"; year=3; status="active"}
    "A112" = @{name="Leo Anderson"; dept="CSE"; year=4; status="active"}
    "A113" = @{name="Maya Patel"; dept="CSE"; year=2; status="active"}
    "A114" = @{name="Noah White"; dept="ME"; year=3; status="active"}
    "A115" = @{name="Olivia Black"; dept="CSE"; year=3; status="active"}
    "A116" = @{name="Paul Green"; dept="IT"; year=2; status="active"}
    "A117" = @{name="Quinn Harris"; dept="CSE"; year=4; status="active"}
    "A118" = @{name="Rachel King"; dept="CSE"; year=3; status="active"}
    "A119" = @{name="Sam Turner"; dept="ECE"; year=2; status="active"}
    "A120" = @{name="Tina Scott"; dept="CSE"; year=3; status="active"}
}

function Test-IDCard {
    param([string]$qrCode)
    
    Write-Host "`n📱 Scanning QR Code: $qrCode" -ForegroundColor Cyan
    Write-Host ("-"*70) -ForegroundColor Gray
    
    # Step 1: Check if readable
    Write-Host "   Step 1: QR Code Scan... " -NoNewline
    Start-Sleep -Milliseconds 200
    Write-Host "✓ Readable" -ForegroundColor Green
    
    # Step 2: Format validation
    Write-Host "   Step 2: Format Check... " -NoNewline
    Start-Sleep -Milliseconds 200
    
    if ($qrCode.Length -ne 4) {
        Write-Host "✗ FAILED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: FAILED - Invalid ID length (must be 4 characters)" -ForegroundColor Red
        return
    }
    
    if (-not $qrCode.StartsWith("A")) {
        Write-Host "✗ FAILED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: FAILED - Invalid ID prefix (must start with 'A')" -ForegroundColor Red
        return
    }
    
    if (-not ($qrCode.Substring(1) -match '^\d{3}$')) {
        Write-Host "✗ FAILED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: FAILED - Invalid ID format (must be A + 3 digits)" -ForegroundColor Red
        return
    }
    
    Write-Host "✓ Valid Format" -ForegroundColor Green
    
    # Step 3: Database lookup
    Write-Host "   Step 3: Database Lookup... " -NoNewline
    Start-Sleep -Milliseconds 200
    
    if (-not $students.ContainsKey($qrCode)) {
        Write-Host "✗ FAILED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: FAILED - Student ID not found in database" -ForegroundColor Red
        return
    }
    
    Write-Host "✓ Found" -ForegroundColor Green
    
    # Step 4: Status check
    $student = $students[$qrCode]
    Write-Host "   Step 4: Status Check... " -NoNewline
    Start-Sleep -Milliseconds 200
    
    if ($student.status -ne "active") {
        Write-Host "✗ FAILED" -ForegroundColor Red
        Write-Host "`n❌ RESULT: FAILED - Student status: $($student.status)" -ForegroundColor Red
        Write-Host "   Student: $($student.name)" -ForegroundColor Yellow
        Write-Host "   Department: $($student.dept), Year $($student.year)" -ForegroundColor Yellow
        return
    }
    
    Write-Host "✓ Active" -ForegroundColor Green
    
    # Success!
    Write-Host "`n✅ RESULT: SUCCESS" -ForegroundColor Green
    Write-Host "   Student ID: $qrCode" -ForegroundColor White
    Write-Host "   Name: $($student.name)" -ForegroundColor White
    Write-Host "   Department: $($student.dept)" -ForegroundColor White
    Write-Host "   Year: $($student.year)" -ForegroundColor White
    Write-Host "   Status: $($student.status)" -ForegroundColor White
}

# Main interactive loop
Write-Host "`n📚 Available Test Cases:" -ForegroundColor Yellow
Write-Host "   Valid Students: A101, A102, A103, A105, A110, A115, A120"
Write-Host "   Suspended: A108"
Write-Host "   Invalid Format: B101, A1, A1234, 123"
Write-Host "   Not Found: A999, A200, A500"
Write-Host "   Type 'list' to see all students"
Write-Host "   Type 'quit' to exit"

while ($true) {
    Write-Host "`n" -NoNewline
    $input = Read-Host "Enter Student ID to test (or command)"
    
    if ($input -eq "quit" -or $input -eq "exit" -or $input -eq "q") {
        Write-Host "`n👋 Thank you for testing! Goodbye.`n" -ForegroundColor Cyan
        break
    }
    
    if ($input -eq "list") {
        Write-Host "`n📋 STUDENT DATABASE:" -ForegroundColor Cyan
        foreach ($id in $students.Keys | Sort-Object) {
            $s = $students[$id]
            $statusColor = if ($s.status -eq "active") { "Green" } else { "Red" }
            $statusText = "$($s.status)"
            Write-Host "   $id - $($s.name) ($($s.dept) Year $($s.year)) - $statusText" -ForegroundColor $statusColor
        }
        continue
    }
    
    if ($input -eq "help" -or $input -eq "?") {
        Write-Host "`n📖 HELP:" -ForegroundColor Cyan
        Write-Host "   Enter any student ID (e.g., A101) to test validation"
        Write-Host "   Commands:"
        Write-Host "      list  - Show all students in database"
        Write-Host "      quit  - Exit the tester"
        Write-Host "      help  - Show this help"
        continue
    }
    
    if ([string]::IsNullOrWhiteSpace($input)) {
        continue
    }
    
    Test-IDCard -qrCode $input
}
