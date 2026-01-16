# Interactive ID Card Validator - PowerShell Version
# This works WITHOUT Python!

$Host.UI.RawUI.WindowTitle = "ID Card Validator - Interactive Tester"
Clear-Host

# Student Database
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

$testCount = 0
$successCount = 0
$failCount = 0

function Show-Header {
    Write-Host "`n================================================================" -ForegroundColor Cyan
    Write-Host "  ID CARD VALIDATOR - INTERACTIVE TESTING" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
}

function Show-Menu {
    Write-Host "`nQuick Test Cases:" -ForegroundColor Yellow
    Write-Host "  Valid: A101, A102, A103, A105, A110, A115, A120" -ForegroundColor Green
    Write-Host "  Suspended: A108" -ForegroundColor Red
    Write-Host "  Not Found: A999, A200, A500" -ForegroundColor Red
    Write-Host "  Invalid: B101, A1, A1234" -ForegroundColor Red
    Write-Host "`nCommands:" -ForegroundColor Yellow
    Write-Host "  'list' - Show all students"
    Write-Host "  'help' - Show this menu"
    Write-Host "  'stats' - Show session statistics"
    Write-Host "  'quit' or 'exit' - Close tester"
}

function Show-AllStudents {
    Write-Host "`n================================================================" -ForegroundColor Cyan
    Write-Host "STUDENT DATABASE (20 Students)" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
    
    $sortedKeys = $students.Keys | Sort-Object
    foreach ($id in $sortedKeys) {
        $s = $students[$id]
        if ($s.status -eq "active") {
            $symbol = "[ACTIVE]"
            $color = "Green"
        } else {
            $symbol = "[SUSPENDED]"
            $color = "Red"
        }
        
        $line = "  {0}: {1,-20} {2,5} Year {3} {4}" -f $id, $s.name, $s.dept, $s.year, $symbol
        Write-Host $line -ForegroundColor $color
    }
}

function Test-IDCard {
    param([string]$qrCode)
    
    Write-Host "`n----------------------------------------------------------------" -ForegroundColor Gray
    Write-Host "Testing ID: $qrCode" -ForegroundColor Cyan
    Write-Host "----------------------------------------------------------------" -ForegroundColor Gray
    
    $script:testCount++
    
    # Step 1: Scan
    Write-Host "`nValidation Steps:" -ForegroundColor White
    Write-Host "  [1/4] QR Code Scan......... " -NoNewline
    Start-Sleep -Milliseconds 200
    Write-Host "PASS" -ForegroundColor Green
    
    # Step 2: Format Check
    Write-Host "  [2/4] Format Check......... " -NoNewline
    Start-Sleep -Milliseconds 200
    
    $formatValid = $true
    $formatReason = ""
    
    if ([string]::IsNullOrEmpty($qrCode)) {
        $formatValid = $false
        $formatReason = "Empty QR code"
    }
    elseif ($qrCode.Length -ne 4) {
        $formatValid = $false
        $formatReason = "Invalid ID length (must be 4 characters)"
    }
    elseif (-not $qrCode.StartsWith("A")) {
        $formatValid = $false
        $formatReason = "Invalid ID prefix (must start with 'A')"
    }
    elseif ($qrCode.Substring(1) -notmatch '^\d{3}$') {
        $formatValid = $false
        $formatReason = "Invalid ID format (must be A + 3 digits)"
    }
    
    if (-not $formatValid) {
        Write-Host "FAIL" -ForegroundColor Red
        Write-Host "        Reason: $formatReason" -ForegroundColor Yellow
        Write-Host "`n================================================================" -ForegroundColor Red
        Write-Host "RESULT: ACCESS DENIED" -ForegroundColor Red
        Write-Host "Reason: $formatReason" -ForegroundColor Yellow
        Write-Host "================================================================" -ForegroundColor Red
        $script:failCount++
        return
    }
    
    Write-Host "PASS" -ForegroundColor Green
    
    # Step 3: Database Lookup
    Write-Host "  [3/4] Database Lookup...... " -NoNewline
    Start-Sleep -Milliseconds 200
    
    if (-not $students.ContainsKey($qrCode)) {
        Write-Host "FAIL" -ForegroundColor Red
        Write-Host "        Reason: Student ID not found in database" -ForegroundColor Yellow
        Write-Host "`n================================================================" -ForegroundColor Red
        Write-Host "RESULT: ACCESS DENIED" -ForegroundColor Red
        Write-Host "Reason: ID not found in database" -ForegroundColor Yellow
        Write-Host "================================================================" -ForegroundColor Red
        $script:failCount++
        return
    }
    
    Write-Host "PASS" -ForegroundColor Green
    
    # Step 4: Status Check
    $student = $students[$qrCode]
    Write-Host "  [4/4] Status Check......... " -NoNewline
    Start-Sleep -Milliseconds 200
    
    if ($student.status -ne "active") {
        Write-Host "FAIL" -ForegroundColor Red
        Write-Host "        Reason: Student status is $($student.status)" -ForegroundColor Yellow
        Write-Host "`n================================================================" -ForegroundColor Red
        Write-Host "RESULT: ACCESS DENIED" -ForegroundColor Red
        Write-Host "Student: $($student.name)" -ForegroundColor White
        Write-Host "Status: $($student.status)" -ForegroundColor Yellow
        Write-Host "================================================================" -ForegroundColor Red
        $script:failCount++
        return
    }
    
    Write-Host "PASS" -ForegroundColor Green
    
    # Success!
    Write-Host "`n================================================================" -ForegroundColor Green
    Write-Host "RESULT: ACCESS GRANTED" -ForegroundColor Green
    Write-Host "Student ID: $qrCode" -ForegroundColor White
    Write-Host "Name: $($student.name)" -ForegroundColor White
    Write-Host "Department: $($student.dept)" -ForegroundColor White
    Write-Host "Year: $($student.year)" -ForegroundColor White
    Write-Host "Status: $($student.status)" -ForegroundColor White
    Write-Host "================================================================" -ForegroundColor Green
    $script:successCount++
}

function Show-Stats {
    Write-Host "`n================================================================" -ForegroundColor Cyan
    Write-Host "SESSION STATISTICS" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "  Tests Run: $testCount" -ForegroundColor White
    Write-Host "  Successful: $successCount" -ForegroundColor Green
    Write-Host "  Failed: $failCount" -ForegroundColor Red
    if ($testCount -gt 0) {
        $rate = [math]::Round(($successCount / $testCount) * 100, 1)
        Write-Host "  Success Rate: $rate%" -ForegroundColor Yellow
    }
    Write-Host "================================================================" -ForegroundColor Cyan
}

# Main Program
Show-Header
Show-Menu

Write-Host "`n================================================================" -ForegroundColor Cyan
Write-Host "Ready to test! Enter a student ID to validate..." -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan

while ($true) {
    Write-Host ""
    $input = Read-Host "Enter ID (or command)"
    
    if ([string]::IsNullOrWhiteSpace($input)) {
        continue
    }
    
    $input = $input.Trim()
    
    # Handle commands
    switch ($input.ToLower()) {
        {$_ -in @('quit', 'exit', 'q')} {
            Show-Stats
            Write-Host "`nThank you for testing! Goodbye.`n" -ForegroundColor Cyan
            Read-Host "Press ENTER to close"
            return
        }
        'list' {
            Show-AllStudents
            continue
        }
        {$_ -in @('help', '?')} {
            Show-Menu
            continue
        }
        'stats' {
            Show-Stats
            continue
        }
        default {
            Test-IDCard -qrCode $input
        }
    }
}
