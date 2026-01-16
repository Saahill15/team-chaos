# Conflict Detection Script
# Identifies duplicate files between current_project and incoming_developer

Write-Host "`n" -ForegroundColor Cyan
Write-Host "  FILE CONFLICT CHECKER" -ForegroundColor White -BackgroundColor DarkYellow
Write-Host "`n" -ForegroundColor Cyan

# Check if folders exist
if (!(Test-Path "current_project")) {
    Write-Host "ERROR: current_project folder not found!" -ForegroundColor Red
    exit 1
}

if (!(Test-Path "incoming_developer")) {
    Write-Host "ERROR: incoming_developer folder not found!" -ForegroundColor Red
    exit 1
}

# Get all files from both locations
Write-Host "Scanning current_project..." -ForegroundColor Gray
$currentFiles = Get-ChildItem "current_project" -Recurse -File | Select-Object Name, FullName, Length, Extension

Write-Host "Scanning incoming_developer..." -ForegroundColor Gray
$incomingFiles = Get-ChildItem "incoming_developer" -Recurse -File -ErrorAction SilentlyContinue | Select-Object Name, FullName, Length, Extension

if ($incomingFiles.Count -eq 0) {
    Write-Host "`n✅ incoming_developer folder is empty - No conflicts!" -ForegroundColor Green
    Write-Host "   New developer can safely add their files here." -ForegroundColor Gray
    exit 0
}

# Find conflicts (same filename)
Write-Host "`nAnalyzing for conflicts..." -ForegroundColor Yellow
$conflicts = @()

foreach ($inFile in $incomingFiles) {
    $match = $currentFiles | Where-Object { $_.Name -eq $inFile.Name }
    if ($match) {
        $conflicts += [PSCustomObject]@{
            FileName = $inFile.Name
            Type = $inFile.Extension
            CurrentSize = $match.Length
            IncomingSize = $inFile.Length
            SizeDiff = [Math]::Abs($inFile.Length - $match.Length)
            CurrentPath = ($match.FullName -replace [regex]::Escape((Get-Location).Path + "\"), "")
            IncomingPath = ($inFile.FullName -replace [regex]::Escape((Get-Location).Path + "\"), "")
        }
    }
}

# Display results
Write-Host "`n" -ForegroundColor Cyan
Write-Host "  RESULTS" -ForegroundColor White -BackgroundColor DarkCyan
Write-Host "`n" -ForegroundColor Cyan

if ($conflicts.Count -eq 0) {
    Write-Host "✅ NO CONFLICTS FOUND!" -ForegroundColor Green
    Write-Host "   All files have unique names - safe to merge!" -ForegroundColor Green
    Write-Host "`n   Total files in current_project: $($currentFiles.Count)" -ForegroundColor Gray
    Write-Host "   Total files in incoming_developer: $($incomingFiles.Count)" -ForegroundColor Gray
} else {
    Write-Host "⚠️  FOUND $($conflicts.Count) FILE CONFLICTS" -ForegroundColor Yellow
    Write-Host "`n   These files exist in BOTH locations:" -ForegroundColor Yellow
    Write-Host "`n"
    
    $conflicts | Format-Table -Property FileName, Type, CurrentSize, IncomingSize, SizeDiff -AutoSize | Out-String | Write-Host
    
    Write-Host "`nDetailed Paths:" -ForegroundColor Cyan
    foreach ($c in $conflicts) {
        Write-Host "`n  File: $($c.FileName)" -ForegroundColor White
        Write-Host "    Current:  $($c.CurrentPath)" -ForegroundColor Gray
        Write-Host "    Incoming: $($c.IncomingPath)" -ForegroundColor Gray
        if ($c.SizeDiff -eq 0) {
            Write-Host "    Status: SAME SIZE (possibly identical)" -ForegroundColor Green
        } else {
            Write-Host "    Status: DIFFERENT SIZE ($($c.SizeDiff) bytes)" -ForegroundColor Yellow
        }
    }
    
    Write-Host "`n" -ForegroundColor Yellow
    Write-Host "  NEXT STEPS:" -ForegroundColor White -BackgroundColor DarkYellow
    Write-Host "`n" -ForegroundColor Yellow
    Write-Host "  1. Review MERGE_CONFLICTS_GUIDE.md for strategies" -ForegroundColor White
    Write-Host "  2. Compare conflicting files manually" -ForegroundColor White
    Write-Host "  3. Decide: Keep Current, Keep Incoming, or Merge Both" -ForegroundColor White
    Write-Host "  4. Run merge_safe.ps1 to auto-rename conflicts" -ForegroundColor White
    Write-Host "`n"
}

# Summary statistics
Write-Host "`n" -ForegroundColor Cyan
Write-Host "  SUMMARY" -ForegroundColor White -BackgroundColor DarkCyan
Write-Host "`n" -ForegroundColor Cyan
Write-Host "  Current project files:     $($currentFiles.Count)" -ForegroundColor Gray
Write-Host "  Incoming developer files:  $($incomingFiles.Count)" -ForegroundColor Gray
Write-Host "  Conflicts found:           $($conflicts.Count)" -ForegroundColor $(if($conflicts.Count -eq 0){'Green'}else{'Yellow'})
Write-Host "  Unique incoming files:     $($incomingFiles.Count - $conflicts.Count)" -ForegroundColor Green
Write-Host "`n"

# Export conflicts to file for reference
if ($conflicts.Count -gt 0) {
    $conflicts | Export-Csv "merge_conflicts_$(Get-Date -Format 'yyyyMMdd_HHmmss').csv" -NoTypeInformation
    Write-Host "  Conflict details saved to: merge_conflicts_*.csv" -ForegroundColor Gray
    Write-Host "`n"
}
