# Team Chaos - Project Organization

## Folder Structure

```
team-chaos/
├── current_project/          # YOUR CURRENT WORKING PROJECT
│   ├── app/                  # Main application files
│   │   ├── app.py           # Flask server (MAIN ENTRY POINT)
│   │   ├── test-dashboard.html
│   │   ├── run.ps1          # Launch scripts
│   │   ├── setup_fresh.ps1
│   │   └── *.bat files
│   ├── backend/             # All Python backend modules
│   │   ├── src/             # Person 1, 2, 5 modules
│   │   ├── IDcard/          # Person 3 - ID card validator
│   │   ├── fingerprint_auth/# Person 3 - Fingerprint
│   │   └── *.py files
│   ├── frontend/            # Person 4 - Main UI
│   ├── frontend_package/    # Person 4 - Student portal
│   ├── data/                # JSON data files
│   └── docs/                # All documentation
│
└── incoming_developer/       # NEW DEVELOPER'S FILES GO HERE
    └── (empty - ready for new work)
```

## How to Run Your App

```powershell
cd current_project\app
& "C:\Users\Jaymit\AppData\Local\Programs\Python\Python312\python.exe" app.py
```

Or use the launcher:
```powershell
cd current_project\app
.\run.ps1
```

## For the New Developer

When the new developer adds their files:
1. They should put their work in `incoming_developer/` folder
2. Keep their folder structure clear and documented
3. Later you can merge by copying their modules into appropriate folders

## Merging Later

When ready to merge:
1. Review files in `incoming_developer/`
2. Copy backend modules → `current_project/backend/`
3. Copy frontend files → `current_project/frontend/`
4. Update `app.py` to import new modules
5. Test the integration

## Current Status

✅ All 5 team members' work is in `current_project/`
✅ Server running at http://localhost:5000
✅ Zero errors - fully functional
✅ Ready for new developer to add their files

## Quick Commands

```powershell
# View your project structure
Get-ChildItem current_project -Recurse -Depth 2 | Select-Object FullName

# View incoming developer area
Get-ChildItem incoming_developer

# Run your app
cd current_project\app
.\run.ps1
```
