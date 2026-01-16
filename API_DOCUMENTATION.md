# TESS API Documentation
## All Modules Integrated - Person 1, 2, 3, 4, 5

---

## 🎯 Base URL
```
http://localhost:5000/api
```

---

## 🔗 Quick Links
- **Main Dashboard:** http://localhost:5000
- **Analytics Dashboard:** http://localhost:5000/analytics
- **API Root:** http://localhost:5000/api
- **Health Check:** http://localhost:5000/api/health

---

## 📋 Available Endpoints

### System Health
#### GET /api/health
Check system health and module status
```json
{
  "status": "healthy",
  "timestamp": "2026-01-16T...",
  "modules": {
    "facial_recognition": "active",
    "database": "active",
    "biometric_auth": "active",
    "analytics": "active"
  }
}
```

---

## 🎭 Person 1 - Facial Recognition Module (Sahil)

### Register Face
**POST** `/api/face/register`
```json
{
  "student_id": "STU10001",
  "face_image": "base64_encoded_image"
}
```

### Recognize Face
**POST** `/api/face/recognize`
```json
{
  "face_image": "base64_encoded_image"
}
```

### Verify Face for Attendance
**POST** `/api/face/verify`
```json
{
  "student_id": "STU10001",
  "face_image": "base64_encoded_image"
}
```

### Get Facial Recognition Stats
**GET** `/api/face/stats`

---

## 🗄️ Person 2 - Database & Backend API

### Get All Students
**GET** `/api/students?department=Computer Science`

### Get Student by ID
**GET** `/api/students/{student_id}`

### Get All Courses
**GET** `/api/courses`

### Get Course by ID
**GET** `/api/courses/{course_id}`

### Mark Attendance
**POST** `/api/attendance/mark`
```json
{
  "student_id": "STU10001",
  "course_id": "CS101",
  "status": "Present",
  "verification_method": "face",
  "confidence_score": 0.95,
  "liveness_passed": true
}
```

### Get Student Attendance Records
**GET** `/api/attendance/student/{student_id}?start_date=2026-01-01&end_date=2026-01-16`

### Get Database Stats
**GET** `/api/database/stats`

---

## 🔐 Person 3 - Biometric Authentication

### Register Fingerprint
**POST** `/api/biometric/fingerprint/register`
```json
{
  "student_id": "STU10001",
  "fingerprint_data": "base64_encoded_fingerprint"
}
```

### Verify Fingerprint
**POST** `/api/biometric/fingerprint/verify`
```json
{
  "student_id": "STU10001",
  "fingerprint_data": "base64_encoded_fingerprint"
}
```

### Register ID Card
**POST** `/api/biometric/idcard/register`
```json
{
  "student_id": "STU10001",
  "card_number": "ID123456"
}
```

### Verify ID Card
**POST** `/api/biometric/idcard/verify`
```json
{
  "student_id": "STU10001",
  "card_number": "ID123456"
}
```

### Multi-Factor Verification
**POST** `/api/biometric/multi-verify`
```json
{
  "student_id": "STU10001",
  "verification_methods": ["fingerprint", "id_card"],
  "verification_data": {
    "fingerprint_data": "base64_data",
    "card_number": "ID123456"
  }
}
```

### Get Biometric Stats
**GET** `/api/biometric/stats`

---

## 📊 Person 5 - Analytics & Reporting

### Get Analytics Overview
**GET** `/api/analytics/overview`

### Get Student Analytics
**GET** `/api/analytics/student/{student_id}?start_date=2026-01-01&end_date=2026-01-16`

### Get Course Analytics
**GET** `/api/analytics/course/{course_id}?start_date=2026-01-01&end_date=2026-01-16`

### Get Class Session Analytics
**GET** `/api/analytics/course/{course_id}/session?date=2026-01-16`

### Get Attendance Trends
**GET** `/api/analytics/trends?period_days=30`

### Get At-Risk Students
**GET** `/api/analytics/at-risk-students?threshold=75&period_days=30`

### Detect Anomalies
**GET** `/api/analytics/anomalies?limit=50&severity=critical`

**POST** `/api/analytics/anomalies/scan`

### Generate Reports
- **GET** `/api/analytics/reports/student/{student_id}?format=pdf`
- **GET** `/api/analytics/reports/course/{course_id}?format=csv`
- **GET** `/api/analytics/reports/defaulters?threshold=75`
- **GET** `/api/analytics/reports/weekly?department_id=CS`

---

## 🧪 Test the API

### Using cURL:

```bash
# Health check
curl http://localhost:5000/api/health

# Get all students
curl http://localhost:5000/api/students

# Get analytics overview
curl http://localhost:5000/api/analytics/overview

# Get student analytics
curl http://localhost:5000/api/analytics/student/STU10001

# Mark attendance
curl -X POST http://localhost:5000/api/attendance/mark \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "STU10001",
    "course_id": "CS101",
    "verification_method": "face",
    "confidence_score": 0.95
  }'
```

### Using JavaScript (Frontend):

```javascript
// Get analytics overview
fetch('http://localhost:5000/api/analytics/overview')
  .then(response => response.json())
  .then(data => console.log(data));

// Mark attendance
fetch('http://localhost:5000/api/attendance/mark', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    student_id: 'STU10001',
    course_id: 'CS101',
    verification_method: 'face',
    confidence_score: 0.95
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## 🔒 Authentication

Most endpoints currently don't require authentication for development. In production, add JWT token:

```bash
curl http://localhost:5000/api/analytics/overview \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## ✅ Integration Status

| Module | Person | Status | Endpoints |
|--------|--------|--------|-----------|
| Facial Recognition | Person 1 (Sahil) | ✅ Active | 4 endpoints |
| Database & Backend | Person 2 | ✅ Active | 8 endpoints |
| Biometric Auth | Person 3 | ✅ Active | 7 endpoints |
| Frontend Dashboard | Person 4 | ✅ Active | 2 dashboards |
| Analytics & Reporting | Person 5 | ✅ Active | 15+ endpoints |

---

## 📝 Notes

- All modules are fully integrated and working
- Sample data is pre-loaded for testing
- Frontend dashboards are connected to APIs
- Multi-factor authentication is supported
- Real-time analytics are available

---

**Last Updated:** January 16, 2026
**Team:** Team Chaos - TESS Project
