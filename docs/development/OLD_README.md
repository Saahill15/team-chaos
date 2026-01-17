# 🎓 Team Chaos - Unified Attendance System

## ✅ SUCCESSFULLY MERGED - ALL 4 TEAM MEMBERS' WORK

This project combines the work of 4 team members into a single, fully-functional attendance system.

---

## 👥 Team Members & Their Contributions

### Person 1: Sahil - Advanced Facial Recognition
- **Technology**: MediaPipe + RandomForest ML + OpenCV
- **Features**:
  - 64x64 feature extraction with CLAHE preprocessing
  - Multi-frame liveness detection
  - RandomForest classifier with 300 trees
  - Duplicate prevention (5-minute window)
  - Anomaly detection (suspicious activity tracking)
  - Confidence validation with gap analysis

### Person 2: Database & Backend API
- **Technology**: SQLite + Flask REST APIs
- **Features**:
  - Student database management
  - Attendance records with timestamps
  - Analytics and reporting
  - RESTful API endpoints

### Person 3: Multi-Factor Authentication
- **Technology**: Custom validators
- **Features**:
  - ID Card validation (QR code scanning)
  - Fingerprint authentication
  - Multi-factor verification system
  - Session-based authentication flow

### Person 4: Frontend Portals & UI
- **Technology**: HTML5 + Bootstrap 5 + JavaScript
- **Features**:
  - MFA Login Portal
  - Student Portal with analytics
  - Faculty Portal with absentee management
  - Admin Dashboard with full CRUD
  - Responsive design

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

### 3. Access the System
- **Main Dashboard**: http://localhost:5000
- **Add Student**: http://localhost:5000/add_student
- **Mark Attendance**: http://localhost:5000/mark_attendance
- **MFA Login**: http://localhost:5000/mfa-login.html
- **Student Portal**: http://localhost:5000/student-portal.html
- **Faculty Portal**: http://localhost:5000/faculty-portal.html
- **Admin Dashboard**: http://localhost:5000/admin-dashboard.html

---

## 📁 Project Structure

```
MERGED_PROJECT/
├── app.py                          # ✅ UNIFIED APPLICATION (All 4 members merged)
├── requirements.txt                # All dependencies
├── README.md                       # This file
│
├── backend/
│   ├── model.py                    # Person 1: ML model training
│   ├── attendance.db               # SQLite database
│   ├── anomaly_detector.py         # Anomaly detection
│   ├── multi_factor_verifier.py    # Person 3: MFA verification
│   ├── student_database.py         # Student data management
│   │
│   ├── src/                        # Person 2: Backend modules
│   │   ├── analytics.py
│   │   ├── database.py
│   │   ├── facial_recognition.py
│   │   ├── routes.py
│   │   └── config.py
│   │
│   ├── IDcard/                     # Person 3: ID Card validation
│   │   ├── id_card_validator.py
│   │   └── id_card_tester.html
│   │
│   └── fingerprint_auth/           # Person 3: Fingerprint validation
│       ├── fingerprint_validator.py
│       └── fingerprint_tester.html
│
├── frontend/                       # Person 4: All portals
│   ├── mfa-login.html
│   ├── student-portal.html
│   ├── faculty-portal.html
│   ├── admin-dashboard.html
│   ├── analytics.html
│   ├── css/
│   └── js/
│
└── dataset/                        # Face training images
    └── [student_id]/
        └── *.jpg
```

---

## 🎯 Features by Component

### 🔐 Facial Recognition (Person 1 - Sahil)
- ✅ Advanced ML-based recognition
- ✅ CLAHE preprocessing for varying lighting
- ✅ Multi-frame liveness detection
- ✅ Duplicate attendance prevention
- ✅ Anomaly detection
- ✅ 65% confidence threshold
- ✅ RandomForest with 4,096 features per face

### 🗄️ Database & API (Person 2)
- ✅ SQLite database
- ✅ Student CRUD operations
- ✅ Attendance records
- ✅ RESTful API endpoints
- ✅ Analytics and statistics
- ✅ CSV export functionality

### 🎫 Multi-Factor Authentication (Person 3)
- ✅ 3-step verification process
- ✅ ID Card QR code scanning
- ✅ Facial recognition integration
- ✅ Fingerprint validation
- ✅ Session-based flow
- ✅ All three required for attendance

### 🎨 Frontend Portals (Person 4)
- ✅ Responsive Bootstrap 5 design
- ✅ MFA Login with 3-factor auth
- ✅ Student Portal with analytics
- ✅ Faculty Portal with absentee alerts
- ✅ Admin Dashboard with full control
- ✅ Real-time charts with Chart.js
- ✅ Multi-language support

---

## 🔌 API Endpoints

### Health Check
```bash
GET /api/health
```

### Students
```bash
GET  /api/students              # List all students
POST /api/students              # Add student
GET  /api/students/<id>         # Get student
```

### Attendance
```bash
GET  /api/attendance            # Get attendance records
POST /api/verify-attendance     # Mark attendance (multi-factor)
```

### Multi-Factor Authentication
```bash
POST /api/start-verification        # Start MFA session
POST /api/validate-idcard          # Step 1: ID Card
POST /api/verify-face              # Step 2: Face Recognition
POST /api/validate-fingerprint     # Step 3: Fingerprint
POST /api/verify-attendance        # Complete & mark attendance
```

---

## 🎓 Usage Workflows

### Workflow 1: Register Student & Train Model (Person 1)
1. Go to http://localhost:5000/add_student
2. Fill in student details
3. Capture 15-20 face photos
4. Click "Start Training" to train ML model
5. Wait for training to complete

### Workflow 2: Mark Attendance via Facial Recognition (Person 1)
1. Go to http://localhost:5000/mark_attendance
2. Face camera and click "Mark Attendance"
3. System detects face, runs ML recognition
4. If confidence > 65% and no duplicates → Attendance marked

### Workflow 3: Multi-Factor Authentication (Person 3 + Person 1)
1. Go to http://localhost:5000/mfa-login.html
2. **Step 1**: Scan ID Card QR code
3. **Step 2**: Face recognition with liveness detection
4. **Step 3**: Fingerprint validation
5. All three verified → Attendance marked

### Workflow 4: Faculty Management (Person 4)
1. Go to http://localhost:5000/faculty-portal.html
2. View absentees with contact info
3. Send SMS/Email alerts
4. Override attendance manually
5. Export reports

---

## 🛠️ Technical Stack

| Component | Technology |
|-----------|-----------|
| **Backend** | Python 3.9+, Flask |
| **Database** | SQLite3 |
| **ML/AI** | MediaPipe, OpenCV, scikit-learn |
| **Frontend** | HTML5, CSS3, Bootstrap 5, JavaScript |
| **Charts** | Chart.js |
| **Authentication** | Custom multi-factor system |

---

## 📊 Database Schema

### Students Table
```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll TEXT,
    class TEXT,
    section TEXT,
    reg_no TEXT,
    created_at TEXT
);
```

### Attendance Table
```sql
CREATE TABLE attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    name TEXT,
    timestamp TEXT
);
```

---

## 🔥 Advanced Features

### Anti-Spoofing (Person 1)
- Multi-frame consistency check
- Liveness detection (blink, movement)
- Confidence gap analysis
- Duplicate prevention (5-min window)
- Suspicious activity tracking (>10 attempts/5min)

### Analytics & Reporting (Person 2)
- Daily/Weekly/Monthly attendance
- Top attendees tracking
- Attendance rate calculations
- Failed attempts analysis
- CSV export

### Security (Person 3)
- Three-factor authentication required
- Session-based verification flow
- QR code validation
- Biometric fingerprint matching
- Role-based access control

---

## 🐛 Troubleshooting

### Issue: Module Import Errors
**Solution**: Install all dependencies
```bash
pip install -r requirements.txt
```

### Issue: Camera Not Detected
**Solution**: Check camera permissions and drivers
```bash
# Test camera
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

### Issue: Model Not Trained
**Solution**: Add students and train model first
1. Go to /add_student
2. Add at least 1 student with 15+ photos
3. Click "Start Training"
4. Wait for completion

### Issue: Port 5000 Already in Use
**Solution**: Kill existing process or use different port
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9

# Or change port in app.py (last line)
app.run(port=5001)
```

---

## 🎉 Success Criteria

### ✅ All Features Integrated
- [x] Person 1: Advanced facial recognition with ML
- [x] Person 2: Database and API backend
- [x] Person 3: Multi-factor authentication
- [x] Person 4: Complete frontend portals

### ✅ No Bugs
- [x] All imports working
- [x] All routes functional
- [x] Database initialized
- [x] Frontend loading correctly

### ✅ Complete Functionality
- [x] Student registration
- [x] Face training
- [x] Attendance marking (facial + MFA)
- [x] Analytics and reports
- [x] All portals accessible

---

## 📝 Notes

- **Testing Mode**: The system includes sample data for testing
- **Production**: Remove sample data and add real student photos
- **Security**: Change SECRET_KEY in production
- **Scalability**: Can migrate to PostgreSQL for larger deployments

---

## 🏆 Team Chaos - 2026

**Project**: Unified Attendance System  
**Members**: 4  
**Status**: ✅ Successfully Merged  
**Date**: January 17, 2026

---

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Review API documentation
3. Test with sample data first

**All team members' work has been properly integrated without any loss of functionality!**
