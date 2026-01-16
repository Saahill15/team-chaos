# Merge Conflict Resolution Guide

## When Similar Files Exist in Both Modules

### Common Scenarios:

#### 1. **Identical File Names, Different Content**
Example: Both have `student_database.py` but with different data

**Options:**
- **Keep Both**: Rename one (e.g., `student_database_v2.py`, `student_database_new.py`)
- **Merge Content**: Combine data from both files
- **Choose Best**: Keep the most complete/recent version

#### 2. **Same Functionality, Different Implementation**
Example: Both have authentication modules

**Options:**
- **Feature Comparison**: Test both, keep the better one
- **Combine Features**: Extract best parts from each
- **Versioned Names**: Keep both as `auth_v1.py` and `auth_v2.py`

#### 3. **Overlapping Database/Data Files**
Example: Both have student records in JSON

**Options:**
- **Data Merge**: Combine unique records, avoid duplicates
- **Separate Databases**: Keep as `students_team1.json` and `students_team2.json`
- **Database Migration**: Merge all data into one unified structure

---

## Step-by-Step Merge Process

### Phase 1: Inspection (BEFORE merging)

```powershell
# Compare directory structures
Get-ChildItem current_project -Recurse -File | Select-Object Name | Sort-Object Name > current_files.txt
Get-ChildItem incoming_developer -Recurse -File | Select-Object Name | Sort-Object Name > incoming_files.txt

# Find duplicate file names
Compare-Object (Get-Content current_files.txt) (Get-Content incoming_files.txt) -IncludeEqual | Where-Object {$_.SideIndicator -eq '=='}
```

### Phase 2: Conflict Detection

Run this script to find conflicts:

```powershell
# Save as: check_conflicts.ps1
$current = Get-ChildItem "current_project" -Recurse -File
$incoming = Get-ChildItem "incoming_developer" -Recurse -File

Write-Host "`n=== FILE CONFLICT ANALYSIS ===" -ForegroundColor Yellow

$conflicts = @()
foreach ($file in $incoming) {
    $match = $current | Where-Object { $_.Name -eq $file.Name }
    if ($match) {
        $conflicts += [PSCustomObject]@{
            FileName = $file.Name
            CurrentPath = $match.FullName
            IncomingPath = $file.FullName
            CurrentSize = $match.Length
            IncomingSize = $file.Length
            SizeDiff = $file.Length - $match.Length
        }
    }
}

if ($conflicts.Count -eq 0) {
    Write-Host "`n✅ NO CONFLICTS - Safe to merge!" -ForegroundColor Green
} else {
    Write-Host "`n⚠️  CONFLICTS FOUND: $($conflicts.Count) files" -ForegroundColor Red
    $conflicts | Format-Table -AutoSize
}
```

### Phase 3: Resolution Strategies

#### Strategy A: **Safe Merge (Rename Duplicates)**
```powershell
# Copies incoming files but renames conflicts
$timestamp = Get-Date -Format "yyyyMMdd"
Get-ChildItem "incoming_developer" -Recurse -File | ForEach-Object {
    $destPath = $_.FullName -replace "incoming_developer", "current_project"
    if (Test-Path $destPath) {
        # Conflict detected - rename incoming file
        $newName = "$($_.BaseName)_new_$timestamp$($_.Extension)"
        $destPath = Join-Path (Split-Path $destPath) $newName
    }
    Copy-Item $_.FullName $destPath -Force
}
```

#### Strategy B: **Backup & Replace**
```powershell
# Backs up current files before overwriting
$backupFolder = "backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
New-Item -ItemType Directory -Path $backupFolder -Force
Copy-Item "current_project" "$backupFolder\current_project" -Recurse
Copy-Item "incoming_developer" "current_project" -Recurse -Force
Write-Host "Backup created in: $backupFolder"
```

#### Strategy C: **Interactive Merge**
```powershell
# Prompts for each conflict
$current = Get-ChildItem "current_project" -Recurse -File
$incoming = Get-ChildItem "incoming_developer" -Recurse -File

foreach ($file in $incoming) {
    $match = $current | Where-Object { $_.Name -eq $file.Name }
    if ($match) {
        Write-Host "`n⚠️  CONFLICT: $($file.Name)" -ForegroundColor Yellow
        Write-Host "  Current:  $($match.Length) bytes - $($match.LastWriteTime)"
        Write-Host "  Incoming: $($file.Length) bytes - $($file.LastWriteTime)"
        
        $choice = Read-Host "Keep: [C]urrent, [I]ncoming, [B]oth (rename incoming), [S]kip"
        
        switch ($choice.ToUpper()) {
            'C' { Write-Host "  Keeping current" -ForegroundColor Green }
            'I' { 
                Copy-Item $file.FullName $match.FullName -Force
                Write-Host "  Replaced with incoming" -ForegroundColor Green
            }
            'B' { 
                $newPath = $match.FullName -replace "\.([^.]+)$", "_new.$1"
                Copy-Item $file.FullName $newPath -Force
                Write-Host "  Saved as: $newPath" -ForegroundColor Green
            }
            'S' { Write-Host "  Skipped" -ForegroundColor Gray }
        }
    }
}
```

---

## Specific File Type Handling

### Python Modules (.py files)
**Best Practice:** Compare functionality, merge imports, combine unique functions
```powershell
# Compare Python files side-by-side
code --diff "current_project\backend\module.py" "incoming_developer\backend\module.py"
```

### Data Files (.json)
**Best Practice:** Merge data arrays, ensure unique IDs
```powershell
# Merge JSON arrays (requires manual review)
$current = Get-Content "current_project\data\students.json" | ConvertFrom-Json
$incoming = Get-Content "incoming_developer\data\students.json" | ConvertFrom-Json
# Combine and remove duplicates based on ID
$merged = $current + $incoming | Sort-Object -Property id -Unique
$merged | ConvertTo-Json | Set-Content "current_project\data\students_merged.json"
```

### Frontend Files (.html, .css, .js)
**Best Practice:** Compare UI/UX, keep better design, merge features
- Compare visually in browser
- Extract unique components
- Merge CSS classes carefully

### Configuration Files
**Best Practice:** Merge settings, keep most permissive/complete
- Combine API endpoints
- Merge environment variables
- Keep all dependencies

---

## Automated Merge Helper

Save this as `merge_helper.ps1`:

```powershell
param(
    [string]$Strategy = "safe" # safe, backup, interactive
)

Write-Host "`n=== MERGE HELPER ===" -ForegroundColor Cyan

# Step 1: Check for conflicts
$conflicts = @()
Get-ChildItem "incoming_developer" -Recurse -File | ForEach-Object {
    $relativePath = $_.FullName -replace [regex]::Escape((Get-Item "incoming_developer").FullName), ""
    $targetPath = Join-Path "current_project" $relativePath
    if (Test-Path $targetPath) {
        $conflicts += [PSCustomObject]@{
            File = $_.Name
            Path = $relativePath
        }
    }
}

if ($conflicts.Count -eq 0) {
    Write-Host "✅ No conflicts found - proceeding with merge..." -ForegroundColor Green
    Copy-Item "incoming_developer\*" "current_project\" -Recurse -Force
    Write-Host "✅ Merge complete!" -ForegroundColor Green
    exit
}

Write-Host "⚠️  Found $($conflicts.Count) conflicts" -ForegroundColor Yellow
$conflicts | Format-Table -AutoSize

switch ($Strategy) {
    "safe" {
        Write-Host "`nUsing SAFE strategy (rename conflicts)..." -ForegroundColor Cyan
        $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
        Get-ChildItem "incoming_developer" -Recurse -File | ForEach-Object {
            $relativePath = $_.FullName -replace [regex]::Escape((Get-Item "incoming_developer").FullName), ""
            $targetPath = Join-Path "current_project" $relativePath
            
            if (Test-Path $targetPath) {
                $newName = "$($_.BaseName)_incoming_$timestamp$($_.Extension)"
                $targetPath = Join-Path (Split-Path $targetPath) $newName
                Write-Host "  Renamed: $newName" -ForegroundColor Yellow
            }
            
            $targetDir = Split-Path $targetPath
            if (!(Test-Path $targetDir)) {
                New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
            }
            Copy-Item $_.FullName $targetPath -Force
        }
        Write-Host "✅ Safe merge complete! Review renamed files." -ForegroundColor Green
    }
    
    "backup" {
        Write-Host "`nUsing BACKUP strategy (backup then overwrite)..." -ForegroundColor Cyan
        $backupFolder = "backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
        Copy-Item "current_project" $backupFolder -Recurse
        Write-Host "  Backup: $backupFolder" -ForegroundColor Green
        Copy-Item "incoming_developer\*" "current_project\" -Recurse -Force
        Write-Host "✅ Merge complete! Backup available." -ForegroundColor Green
    }
    
    "interactive" {
        Write-Host "`nUsing INTERACTIVE strategy..." -ForegroundColor Cyan
        # Interactive logic here (see Strategy C above)
        Write-Host "Review each conflict manually" -ForegroundColor Yellow
    }
}
```

---

## Quick Commands

```powershell
# Check for conflicts
.\check_conflicts.ps1

# Safe merge (keeps both versions)
.\merge_helper.ps1 -Strategy safe

# Backup and merge
.\merge_helper.ps1 -Strategy backup

# Interactive merge
.\merge_helper.ps1 -Strategy interactive
```

---

## Recommendation

1. **ALWAYS backup first**
2. **Start with conflict detection**
3. **Use safe merge** for first attempt
4. **Manually review** renamed files
5. **Test thoroughly** after merge
6. **Commit to version control** if using Git

---

## Emergency Rollback

If merge goes wrong:
```powershell
# Restore from backup
Remove-Item "current_project" -Recurse -Force
Copy-Item "backup_YYYYMMDD_HHMMSS\current_project" "current_project" -Recurse
```
