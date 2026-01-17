# 🎓 Multi-Factor Attendance System

**A comprehensive biometric attendance system with facial recognition, QR code scanning, and fingerprint authentication.**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)](https://www.mysql.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.5+-red.svg)](https://opencv.org/)

---

## ✨ Features

### 🔐 Multi-Factor Authentication
- **QR Code Scanning** - ID card validation
- **Facial Recognition** - ML-powered face verification with liveness detection
- **Fingerprint Authentication** - Hash-based fingerprint verification
- **Zero-Trust Security** - All factors required for attendance marking

### 📊 Analytics & Reporting
- Real-time attendance dashboard
- Student attendance statistics
- Absentee tracking
- Late arrival detection
- Weekly/monthly reports
- Export to CSV/Excel

### 👥 Portals
- **Student Portal** - View attendance history, QR code, profile
- **Faculty Portal** - Mark attendance, view analytics, manage classes
- **Admin Dashboard** - Full CRUD operations, system management
- **Kiosk Mode** - Touch-free attendance marking

### 🤖 Advanced Features
- MediaPipe + RandomForest ML model
- 64x64 facial feature extraction
- CLAHE image preprocessing
- Anomaly detection
- Duplicate prevention (5-minute window)
- Session-based verification flow

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- MySQL Server (XAMPP recommended)
- Webcam for facial recognition

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd MERGED_PROJECT
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure MySQL Database**
```bash
# Start XAMPP MySQL on port 3307
# Create database 'tess_db'
# Tables will be auto-created on first run
```

4. **Run the application**
```bash
python3 attendance_app.py
```

5. **Access the system**
```
🌐 Main Kiosk:      http://localhost:8080/kiosk
📋 Registration:    http://localhost:8080/frontend/student-registration.html
👨‍🏫 Faculty Portal:  http://localhost:8080/frontend/faculty-portal.html
👤 Student Portal:  http://localhost:8080/frontend/student-portal.html
```

---

## 📁 Project Structure

```
MERGED_PROJECT/
├── attendance_app.py              # Main server application
├── requirements.txt               # Python dependencies
├── README.md                      # This file
│
├── backend/                       # Backend modules
│   ├── model.py                   # ML facial recognition model
│   ├── anomaly_detector.py        # Anomaly detection system
│   ├── student_database.py        # Database management
│   ├── IDcard/                    # QR code validation
│   └── fingerprint_auth/          # Fingerprint system
│
├── frontend/                      # Frontend UI
│   ├── student-registration.html  # Registration page
│   ├── faculty-portal.html        # Faculty dashboard
│   └── student-portal.html        # Student dashboard
│
├── kiosk/                         # Kiosk interface
│   ├── index.html                 # Main kiosk UI
│   ├── modal.js                   # Attendance modal logic
│   ├── camera.js                  # Camera handling
│   └── style.css                  # Kiosk styling
│
└── dataset/                       # Student face images
    └── {STUDENT_ID}/              # One folder per student
```

---

## 🔌 API Endpoints

### Student Management
- `POST /api/register-student` - Register new student
- `GET /api/students` - Get all students
- `GET /api/students?id={ID}` - Get student by ID

### Attendance
- `POST /api/attendance` - Record attendance
- `GET /api/attendance` - Get attendance records
- `GET /api/attendance?date=today` - Filter by date

### Analytics
- `GET /api/analytics` - Get dashboard statistics
- `GET /api/statistics` - Get detailed statistics

### Verification
- `POST /api/verify-face` - Verify face matches student

---

## 🎯 Usage

### For Students

1. **Register**
   - Go to registration page
   - Fill in details
   - Record 5-second video for facial training
   - Enter fingerprint code
   - Download QR code

2. **Mark Attendance**
   - Go to kiosk
   - Show QR code to camera
   - Capture face for verification
   - Enter fingerprint code
   - Done! ✅

### For Faculty

1. **Access Faculty Portal**
   - Navigate to faculty portal
   - View real-time statistics
   - Export reports

2. **Manage Attendance**
   - View attendance by class/date
   - Manual override if needed
   - Send alerts to absentees

---

## 🛠️ Configuration

### MySQL Configuration
```python
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'tess_db',
    'port': 3307
}
```

---

## 🔒 Security Features

- **Multi-factor verification** - 3 independent authentication factors
- **Duplicate prevention** - Prevents multiple marks within 5 minutes
- **Liveness detection** - Prevents photo/video spoofing
- **Hash-based fingerprints** - Secure storage
- **Anomaly detection** - Tracks suspicious activities

---

## 📊 Database Schema

### Tables
- **students** - Student information
- **attendance** - Attendance records
- **fingerprints** - Fingerprint templates
- **facial_scans** - Facial recognition data
- **biometric_data** - Additional biometric info

---

## 🧪 Testing

```bash
# Test students API
curl http://localhost:8080/api/students

# Test analytics
curl http://localhost:8080/api/analytics

# Test attendance
curl "http://localhost:8080/api/attendance?date=today"
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 🙏 Acknowledgments

- MediaPipe for face detection
- OpenCV for image processing
- Flask for web framework
- MySQL for database

---

## 🎉 Team

**Team Chaos** - Unified Attendance System

- Advanced Facial Recognition (MediaPipe + ML)
- Database & Backend API
- Multi-Factor Authentication
- Frontend Portals & UI

---

**Made with ❤️ for better attendance management**
