# Team Chaos - Multi-Factor Attendance Verification System

## 🏗️ Project Structure for Team Collaboration

```
team-chaos/
├── backend/                    # Backend Team - Python Development
│   ├── app.py                 # ⭐ Flask API Server (NEW)
│   ├── requirements.txt       # ⭐ Python dependencies (NEW)
│   ├── IDcard/                # ID Card Validation Module
│   │   ├── id_card_validator.py
│   │   ├── id_card_tester.html
│   │   ├── test_id_card.py
│   │   ├── test_id_card_comprehensive.py
│   │   └── ID_CARD_DOCS.md
│   ├── fingerprint_auth/     # Fingerprint Validation Module
│   │   ├── fingerprint_validator.py
│   │   ├── fingerprint_tester.html
│   │   ├── fingerprint_test_all_cases.html
│   │   └── test_fingerprint.py
│   ├── anomaly_detector.py    # Rule-based anomaly detection
│   ├── multi_factor_verifier.py # Multi-factor integration
│   ├── student_database.py    # Unified student database
│   ├── multi_factor_demo.py   # Interactive demo script
│   ├── test_multi_factor.py   # Comprehensive test suite
│   └── [other Python modules]
│
├── frontend/                   # Frontend Team - Web Development
│   ├── api-client.js          # ⭐ API Client Library (NEW)
│   ├── api_tester.html        # ⭐ API Testing Interface (NEW)
│   ├── master_dashboard.html  # Main unified dashboard
│   ├── multi_factor_tester.html # Multi-factor verification UI
│   ├── multi_factor_logic.js  # Verification logic (JavaScript)
│   └── dashboard.html         # Anomaly detection dashboard
│
├── data/                       # Sample Data & Test Files
│   ├── batch_attendance_records.json
│   ├── sample_input.json
│   └── detected_anomalies.json
│
├── docs/                       # Documentation
│   ├── README.md
│   ├── INSTRUCTIONS.md
│   ├── HOW_TO_TEST.txt
│   ├── MANUAL_TESTING_GUIDE.md
│   └── TEST_RESULTS.txt
│
├── start_api_server.bat       # ⭐ API Server Launcher (NEW)
├── start_api_server.ps1       # ⭐ API Server Launcher PowerShell (NEW)
├── API_SERVER_GUIDE.md        # ⭐ API Quick Start Guide (NEW)
├── API_INTEGRATION.md         # Backend-Frontend API Contract
├── PROJECT_STRUCTURE.md       # This file
└── [other launcher scripts]   # Quick launch scripts
```

---

## 👥 Team Responsibilities

### **Backend Team (Python Developers)**
**Location:** `backend/` folder

**Responsibilities:**
- ✅ ID Card validation logic (`IDcard/`)
- ✅ Fingerprint biometric validation (`fingerprint_auth/`)
- ✅ Anomaly detection engine (`anomaly_detector.py`)
- ✅ Multi-factor verification system (`multi_factor_verifier.py`)
- ✅ Student database management (`student_database.py`)
- ✅ **Flask API Server** (`app.py`) - **NEW!** ⭐
- ✅ REST API endpoints for frontend integration
- ✅ Unit tests and integration tests
- ✅ Python API development

**Key Files:**
- `backend/app.py` - **Flask API Server (11 endpoints)** ⭐
- `backend/requirements.txt` - **Python dependencies (Flask, Flask-CORS)** ⭐
- `backend/anomaly_detector.py` - 5 rule-based anomaly detection
- `backend/multi_factor_verifier.py` - 3-factor verification orchestrator
- `backend/student_database.py` - 20 enrolled students
- `backend/IDcard/id_card_validator.py` - QR code validation (4 steps)
- `backend/fingerprint_auth/fingerprint_validator.py` - Biometric validation (5 steps)

**Quick Start:**
```bash
# Install dependencies (first time only)
cd backend
pip install -r requirements.txt

# Start API Server
python app.py
# Server runs on http://localhost:5000

# Or use launcher scripts
./start_api_server.bat     # Windows
./start_api_server.ps1     # PowerShell

# Run tests
python test_multi_factor.py
python IDcard/test_id_card_comprehensive.py
python fingerprint_auth/test_fingerprint.py
```

---

### **Frontend Team (Web Developers)**
**Location:** `frontend/` folder

**Responsibilities:**
- ✅ User interface design and implementation
- ✅ Interactive dashboards and visualizations
- ✅ Real-time validation feedback
- ✅ Browser-based testing interfaces
- ✅ **API integration with backend** ⭐
- ✅ **REST API client library** (`api-client.js`) - **NEW!** ⭐
- ✅ Responsive design

**Key Files:**
- `frontend/api-client.js` - **JavaScript API Client Library** ⭐
- `frontend/api_tester.html` - **API Integration Testing Interface** ⭐
- `frontend/master_dashboard.html` - Unified system dashboard (all modules)
- `frontend/multi_factor_tester.html` - 3-factor verification interface
- `frontend/multi_factor_logic.js` - JavaScript validation logic
- `frontend/dashboard.html` - Anomaly detection visualization

**Quick Start:**
```bash
# 1. Start backend API server first
cd backend
python app.py

# 2. Open frontend (in new terminal/browser)
Start-Process frontend/api_tester.html     # Test API integration
Start-Process frontend/master_dashboard.html # Main dashboard

# Or directly in browser
chrome frontend/api_tester.html
```

**Using API Client:**
```html
<script src="api-client.js"></script>
<script>
    // Example: Verify attendance
    apiClient.verifyAttendance({
        qr_id: 'A101',
        face_id: 'A101',
        fingerprint_id: 'A101',
        fingerprint_quality: 85,
        liveness_passed: true
    }).then(result => console.log(result));
</script>
```

---

## 🔗 API Integration Points

**⭐ API Server is now live! Backend and frontend teams can integrate using REST APIs.**

### Quick Integration Guide

1. **Backend Team:** Start the Flask API server
   ```bash
   cd backend
   python app.py
   # Server: http://localhost:5000
   ```

2. **Frontend Team:** Use the API client library
   ```html
   <script src="api-client.js"></script>
   <script>
       // All API methods available through apiClient object
       await apiClient.verifyAttendance({...});
       await apiClient.getAllStudents();
       await apiClient.detectAnomalies([...]);
   </script>
   ```

3. **Test Integration:** Open API tester
   ```bash
   Start-Process frontend/api_tester.html
   ```

### Available API Endpoints (11 total)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Server health check |
| GET | `/api/students` | Get all enrolled students |
| GET | `/api/students/{id}` | Get specific student |
| GET | `/api/students/{id}/enrolled` | Check enrollment status |
| POST | `/api/verify-attendance` | Multi-factor verification |
| POST | `/api/verify-attendance/batch` | Batch verification |
| GET | `/api/statistics` | Verification statistics |
| GET | `/api/report` | Comprehensive report |
| POST | `/api/validate-idcard` | ID card validation |
| POST | `/api/validate-fingerprint` | Fingerprint validation |
| POST | `/api/detect-anomalies` | Anomaly detection |

**📚 Full API Documentation:** See [API_SERVER_GUIDE.md](API_SERVER_GUIDE.md) and [API_INTEGRATION.md](API_INTEGRATION.md)

---

## 🔗 Legacy Direct Integration (Without API Server)

### Backend → Frontend Communication

#### **1. Anomaly Detection API**
```python
# Backend: backend/anomaly_detector.py
def detect_anomalies(records: List[Dict]) -> Dict
# Input: JSON array of attendance records
# Output: Detected anomalies with risk scores
```

```javascript
// Frontend: Call from JavaScript
fetch('/api/detect-anomalies', {
    method: 'POST',
    body: JSON.stringify(attendanceRecords)
})
```

#### **2. Multi-Factor Verification API**
```python
# Backend: backend/multi_factor_verifier.py
def verify_attendance(face_id, qr_id, fingerprint_id, fingerprint_quality, liveness_passed)
# Returns: verification result with decision, risk score, anomalies
```

```javascript
// Frontend: multi_factor_logic.js
function verifyAttendance() {
    // Currently runs client-side
    // To integrate with backend, replace with API call
}
```

#### **3. Student Database API**
```python
# Backend: backend/student_database.py
def get_student(student_id: str) -> Dict
def get_all_students() -> Dict
def is_student_enrolled(student_id: str) -> bool
```

---

## 🚀 Quick Start Guide

### **Backend Setup (Python Team)**
```bash
# Navigate to backend folder
cd backend

# No external dependencies needed (uses Python standard library only)
python --version  # Requires Python 3.7+

# Run tests
python test_multi_factor.py

# Run demo
python multi_factor_demo.py
```

### **Frontend Setup (Web Team)**
```bash
# Navigate to frontend folder
cd frontend

# Open main dashboard
start master_dashboard.html

# Or use Python simple server
python -m http.server 8000
# Then open: http://localhost:8000/master_dashboard.html
```

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Layer (Browser)                  │
│  master_dashboard.html → multi_factor_tester.html           │
│  (JavaScript validation logic for real-time feedback)        │
└────────────────────────┬────────────────────────────────────┘
                         │ API Calls (Future Integration)
                         │
┌────────────────────────▼────────────────────────────────────┐
│                    Backend Layer (Python)                    │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Multi-Factor Verifier (Orchestrator)         │  │
│  └──────────┬───────────────┬───────────────┬───────────┘  │
│             │               │               │               │
│  ┌──────────▼─────┐ ┌──────▼──────┐ ┌──────▼──────────┐  │
│  │   Factor 1:    │ │  Factor 2:   │ │   Factor 3:     │  │
│  │   ID Card      │ │Face Recognition│ │ Fingerprint    │  │
│  │   (QR Code)    │ │  (Simulated)  │ │  (Biometric)   │  │
│  │  4-step check  │ │               │ │  5-step check   │  │
│  └────────────────┘ └──────────────┘ └─────────────────┘  │
│             │               │               │               │
│  ┌──────────▼───────────────▼───────────────▼───────────┐  │
│  │         Identity Consistency Verification            │  │
│  │       (Detects proxy attendance attempts)            │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │           Anomaly Detection Engine                    │  │
│  │     (5 rules: time, location, frequency, etc.)       │  │
│  └──────────────────────────────────────────────────────┘  │
│                         │                                   │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │            Student Database (20 students)            │  │
│  │         Single source of truth for all data          │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

---

## 🧪 Testing Strategy

### **Backend Tests**
| Module | Test File | Status |
|--------|-----------|--------|
| ID Card | `backend/IDcard/test_id_card_comprehensive.py` | ✅ 44 tests |
| Fingerprint | `backend/fingerprint_auth/test_fingerprint.py` | ✅ 19 tests |
| Multi-Factor | `backend/test_multi_factor.py` | ✅ 28 tests |
| Anomaly | Test via sample data | ✅ Functional |

### **Frontend Tests**
| Interface | Location | Features |
|-----------|----------|----------|
| Master Dashboard | `frontend/master_dashboard.html` | All-in-one testing |
| ID Card Tester | `backend/IDcard/id_card_tester.html` | 4-step validation |
| Fingerprint Tester | `backend/fingerprint_auth/fingerprint_tester.html` | 5-step validation |
| Comprehensive FP | `backend/fingerprint_auth/fingerprint_test_all_cases.html` | 6 test scenarios |
| Multi-Factor | `frontend/multi_factor_tester.html` | 6 quick tests |

---

## 📁 File Ownership

### **Backend Team Owns:**
- All `.py` files
- Test scripts
- Database schema
- API logic
- Validation algorithms

### **Frontend Team Owns:**
- All `.html` files
- All `.js` files (except backend imports)
- CSS styling
- User interface
- Dashboard layouts

### **Shared:**
- `data/` folder - Sample test data
- `docs/` folder - Documentation
- JSON data formats (agreed API contract)

---

## 🔄 Workflow for Collaboration

### **1. Backend Makes Changes**
```bash
# Backend developer workflow
cd backend
# Make changes to Python files
# Run tests
python test_multi_factor.py
# Commit changes
git add backend/
git commit -m "Updated validation logic"
git push origin backend-feature
```

### **2. Frontend Makes Changes**
```bash
# Frontend developer workflow
cd frontend
# Make changes to HTML/JS files
# Test in browser
start master_dashboard.html
# Commit changes
git add frontend/
git commit -m "Updated dashboard UI"
git push origin frontend-feature
```

### **3. Integration Testing**
```bash
# Test complete system
cd team-chaos
start frontend/master_dashboard.html
# Verify all modules work together
```

---

## 🎯 Current System Status

### ✅ **Completed Features**
- [x] Anomaly Detection Engine (5 rules)
- [x] ID Card Validator (Factor 1, 4 steps)
- [x] Fingerprint Validator (Factor 3, 5 steps)
- [x] Multi-Factor Verification System
- [x] Student Database (20 students)
- [x] Web Testing Interfaces
- [x] Comprehensive Test Suites
- [x] Interactive Demos
- [x] Master Dashboard

### 🔄 **Recommended Next Steps**
1. Create REST API endpoints for backend
2. Integrate frontend with live backend
3. Add real face recognition (Factor 2)
4. Implement database persistence
5. Add admin panel for student management
6. Deploy to production server

---

## 💡 Key Features

### **Multi-Factor Authentication**
- **Factor 1:** ID Card (QR Code) - Physical credential validation
- **Factor 2:** Face Recognition - Biometric identification (simulated)
- **Factor 3:** Fingerprint - Biometric verification with quality check (60+ threshold)

### **Anomaly Detection Rules**
1. **Unusual Time** - Attendance outside normal hours (6:00-22:00)
2. **Rapid Location Change** - Different locations within 10 minutes
3. **Multiple Locations** - Attendance from 3+ locations in one day
4. **Suspicious Patterns** - Regular unusual attendance patterns
5. **Excessive Frequency** - Too many check-ins in short period

### **Risk Scoring System**
- Face Recognition Failure: +30 points
- ID Card Invalid: +30 points
- Fingerprint Failure: +30 points
- Identity Mismatch: +40 points (proxy attendance)
- Account Suspended: +50 points
- **Total Scale:** 0-170 points

### **Decisions**
- **APPROVED** - Risk score 0, all factors valid
- **APPROVED_WITH_WARNING** - Low risk score, minor issues
- **DENIED** - High risk score, major issues, or identity mismatch

---

## 📞 Team Contact

**Backend Team:** Python developers working on validation logic and APIs
**Frontend Team:** Web developers working on user interface and dashboards

**Project:** Team Chaos Attendance System
**Hackathon:** 2026 College Attendance Challenge
**Goal:** Prevent proxy attendance through multi-factor verification

---

## 🛠️ Technology Stack

**Backend:**
- Python 3.7+ (Standard Library only, no external dependencies)
- JSON for data exchange
- Modular architecture

**Frontend:**
- HTML5
- CSS3 (Gradients, animations)
- Vanilla JavaScript (No frameworks)
- Responsive design

**Data:**
- JSON format
- 20 enrolled students
- Sample attendance records

---

## 📝 Notes

- All Python code uses **standard library only** - no pip install required
- Frontend runs entirely in browser - no server needed for testing
- Student database is in-memory (Python dict) - can be migrated to real DB later
- Face recognition is simulated - can integrate real CV models later
- All modules are independent and can be developed in parallel

---

**Last Updated:** January 16, 2026  
**Version:** 1.0  
**Team:** Chaos  
**Status:** Ready for Collaboration 🚀
