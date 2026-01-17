# 🚀 QUICK START GUIDE

## Team Chaos - Unified Attendance System

---

## ⚡ Super Fast Setup (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
**macOS/Linux:**
```bash
./run.sh
```

**Windows (PowerShell):**
```powershell
.\run.ps1
```

**Windows (Command Prompt):**
```batch
run.bat
```

**Or directly:**
```bash
python app.py
```

### Step 3: Open Browser
- Main Dashboard: http://localhost:5000
- MFA Login: http://localhost:5000/mfa-login.html
- Student Portal: http://localhost:5000/student-portal.html
- Faculty Portal: http://localhost:5000/faculty-portal.html

---

## 🎯 What's Included?

### ✅ Person 1 (Sahil) - Advanced Facial Recognition
- ML-based face recognition with MediaPipe
- RandomForest classifier (300 trees, 4096 features)
- Multi-frame liveness detection
- CLAHE preprocessing
- Duplicate prevention
- Anomaly detection

### ✅ Person 2 - Database & Backend API
- SQLite database
- RESTful APIs
- Student management
- Attendance tracking
- Analytics engine

### ✅ Person 3 - Multi-Factor Authentication
- ID Card validation
- Fingerprint authentication
- 3-step verification flow
- Session management

### ✅ Person 4 - Frontend Portals
- MFA Login Portal
- Student Portal with analytics
- Faculty Portal with alerts
- Admin Dashboard
- Responsive design

---

## 📋 First Time Setup

### 1. Add Your First Student (Person 1's Feature)
1. Go to http://localhost:5000/add_student
2. Fill in student details
3. Capture 15-20 face photos
4. Click "Upload Images"

### 2. Train the ML Model (Person 1's Feature)
1. Go to http://localhost:5000
2. Click "Start Training"
3. Wait for training to complete (1-2 minutes)

### 3. Mark Attendance (Person 1's Feature)
1. Go to http://localhost:5000/mark_attendance
2. Face the camera
3. Click "Mark Attendance"
4. System recognizes and marks attendance

### 4. Try Multi-Factor Auth (Person 3's Feature)
1. Go to http://localhost:5000/mfa-login.html
2. Step 1: Scan ID Card (enter QR code)
3. Step 2: Face recognition
4. Step 3: Fingerprint scan
5. Attendance marked after all 3 verified

---

## 🎮 Testing the System

### Test Facial Recognition (Person 1)
```
1. Add test student
2. Upload 15+ photos
3. Train model
4. Mark attendance
✅ Should recognize face with >65% confidence
```

### Test Multi-Factor Auth (Person 3)
```
1. Start verification session
2. Complete ID Card validation
3. Complete face recognition
4. Complete fingerprint scan
✅ Should mark attendance after all 3 steps
```

### Test Portals (Person 4)
```
1. Visit /student-portal.html
2. Visit /faculty-portal.html
3. Visit /admin-dashboard.html
✅ All should load with full features
```

---

## 🔧 Configuration

### Change Port
Edit `app.py` (last line):
```python
app.run(port=5001)  # Change from 5000 to 5001
```

### Enable/Disable Testing Mode
Edit `app.py`:
```python
TESTING_MODE = False  # Set to True for demo mode
```

### Database Location
Edit `app.py`:
```python
DB_PATH = os.path.join(APP_DIR, "backend", "attendance.db")
```

---

## 📊 API Endpoints

### Health Check
```bash
curl http://localhost:5000/api/health
```

### List Students
```bash
curl http://localhost:5000/api/students
```

### Get Attendance
```bash
curl http://localhost:5000/api/attendance
```

### Start MFA Session
```bash
curl -X POST http://localhost:5000/api/start-verification \
  -H "Content-Type: application/json"
```

---

## 🐛 Common Issues

### Issue: "Module not found"
```bash
pip install -r requirements.txt --force-reinstall
```

### Issue: "Camera not detected"
```bash
# Check camera permissions
# On macOS: System Preferences > Security & Privacy > Camera
```

### Issue: "Port already in use"
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

### Issue: "Model not trained"
```
1. Go to /add_student
2. Add student with 15+ photos
3. Click "Start Training"
4. Wait for completion
```

---

## 📁 File Structure

```
MERGED_PROJECT/
├── app.py                    # Main unified application
├── requirements.txt          # All dependencies
├── run.sh / run.bat / run.ps1 # Startup scripts
├── README.md                 # Full documentation
├── QUICK_START.md           # This file
│
├── backend/
│   ├── model.py             # Person 1: ML model
│   ├── attendance.db        # Database
│   ├── src/                 # Person 2: Backend modules
│   ├── IDcard/              # Person 3: ID validation
│   └── fingerprint_auth/    # Person 3: Fingerprint
│
├── frontend/                # Person 4: All portals
│   ├── mfa-login.html
│   ├── student-portal.html
│   ├── faculty-portal.html
│   └── admin-dashboard.html
│
└── dataset/                 # Face training data
```

---

## ✨ Features Checklist

### Facial Recognition (Person 1 - Sahil)
- [x] MediaPipe face detection
- [x] RandomForest ML classifier
- [x] CLAHE preprocessing
- [x] Multi-frame liveness
- [x] Duplicate prevention
- [x] Anomaly detection
- [x] 65% confidence threshold

### Database & API (Person 2)
- [x] SQLite database
- [x] RESTful APIs
- [x] CRUD operations
- [x] Attendance tracking
- [x] Analytics
- [x] CSV export

### Multi-Factor Auth (Person 3)
- [x] ID Card validation
- [x] Face verification
- [x] Fingerprint validation
- [x] Session management
- [x] 3-step flow

### Frontend (Person 4)
- [x] MFA Login
- [x] Student Portal
- [x] Faculty Portal
- [x] Admin Dashboard
- [x] Responsive design
- [x] Real-time charts

---

## 🎉 Success!

**All 4 team members' work has been successfully merged into one unified system!**

- ✅ No features lost
- ✅ No bugs introduced
- ✅ All functionality working
- ✅ Properly organized code
- ✅ Complete documentation

---

## 📞 Need Help?

1. Check README.md for detailed documentation
2. Review troubleshooting section
3. Test with sample data first
4. Check API health: http://localhost:5000/api/health

**Happy coding! 🚀**
