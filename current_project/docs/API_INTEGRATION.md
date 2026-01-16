# API Integration Guide - Backend ↔ Frontend

## 🔗 Communication Contract Between Teams

This document defines how the **Backend Team** (Python) and **Frontend Team** (Web) collaborate through APIs.

---

## 📋 Data Formats (JSON)

### Student Record
```json
{
  "student_id": "A101",
  "name": "Rahul Sharma",
  "department": "CSE",
  "year": 3,
  "status": "active",  // "active" or "suspended"
  "fingerprint_template": "FP_A101_TEMPLATE",
  "enrolled_date": "2023-08-01"
}
```

### Attendance Record
```json
{
  "student_id": "A101",
  "timestamp": "2026-01-16T09:00:00",
  "location": "Building A - Room 301",
  "device_id": "D1"
}
```

### Verification Request
```json
{
  "qr_id": "A101",           // From ID card scan
  "face_id": "A101",          // From face recognition
  "fingerprint_id": "A101",   // From fingerprint scan
  "fingerprint_quality": 85,  // 0-100 quality score
  "liveness_passed": true,    // Boolean
  "timestamp": "2026-01-16T09:00:00",
  "device_id": "D1"
}
```

### Verification Response
```json
{
  "decision": "APPROVED",  // "APPROVED", "APPROVED_WITH_WARNING", or "DENIED"
  "risk_score": 0,         // 0-170 scale
  "identity_consistent": true,
  "timestamp": "2026-01-16T09:00:05",
  "validation_results": {
    "id_card": {
      "valid": true,
      "status": "SUCCESS",
      "message": "Valid ID card",
      "steps": [...]
    },
    "face_recognition": {
      "valid": true,
      "confidence": 95,
      "message": "Face recognized"
    },
    "fingerprint": {
      "valid": true,
      "quality_score": 85,
      "match_score": 97,
      "liveness_passed": true,
      "message": "Fingerprint verified"
    }
  },
  "anomalies": [],
  "reason": "All verification factors passed"
}
```

---

## 🎯 API Endpoints (Future Implementation)

### **1. Student Management**

#### Get Student by ID
```
GET /api/students/{student_id}
```
**Response:**
```json
{
  "success": true,
  "student": {
    "student_id": "A101",
    "name": "Rahul Sharma",
    "department": "CSE",
    "year": 3,
    "status": "active"
  }
}
```

#### Get All Students
```
GET /api/students
```
**Response:**
```json
{
  "success": true,
  "count": 20,
  "students": [...]
}
```

---

### **2. Multi-Factor Verification**

#### Verify Attendance
```
POST /api/verify-attendance
Content-Type: application/json
```
**Request Body:**
```json
{
  "qr_id": "A101",
  "face_id": "A101",
  "fingerprint_id": "A101",
  "fingerprint_quality": 85,
  "liveness_passed": true,
  "device_id": "D1"
}
```

**Response:** (See Verification Response format above)

#### Batch Verify
```
POST /api/verify-attendance/batch
Content-Type: application/json
```
**Request Body:**
```json
{
  "records": [
    {
      "qr_id": "A101",
      "face_id": "A101",
      "fingerprint_id": "A101",
      "fingerprint_quality": 90,
      "liveness_passed": true
    },
    ...
  ]
}
```

**Response:**
```json
{
  "success": true,
  "total": 15,
  "results": [...]
}
```

---

### **3. Anomaly Detection**

#### Detect Anomalies
```
POST /api/detect-anomalies
Content-Type: application/json
```
**Request Body:**
```json
{
  "records": [
    {
      "student_id": "A101",
      "timestamp": "2026-01-16T09:00:00",
      "location": "Building A - Room 301",
      "device_id": "D1"
    },
    ...
  ]
}
```

**Response:**
```json
{
  "success": true,
  "summary": {
    "total_records": 22,
    "anomalies_detected": 5,
    "anomaly_rate": 22.7,
    "highest_risk_score": 70
  },
  "anomalies": [
    {
      "student_id": "A101",
      "type": "rapid_location_change",
      "risk_score": 40,
      "reason": "Location changed in 5 minutes",
      "timestamp": "2026-01-16T09:05:00",
      "details": {
        "previous_location": "Building A",
        "current_location": "Building C",
        "time_difference": 5
      }
    },
    ...
  ]
}
```

---

### **4. ID Card Validation**

#### Verify ID Card
```
POST /api/validate-idcard
Content-Type: application/json
```
**Request Body:**
```json
{
  "qr_code": "A101",
  "device_id": "D1"
}
```

**Response:**
```json
{
  "valid": true,
  "status": "SUCCESS",
  "student": {
    "student_id": "A101",
    "name": "Rahul Sharma",
    "status": "active"
  },
  "validation_steps": [
    {"step": "QR Scan", "status": "PASS"},
    {"step": "Format Check", "status": "PASS"},
    {"step": "Database Lookup", "status": "PASS"},
    {"step": "Status Check", "status": "PASS"}
  ]
}
```

---

### **5. Fingerprint Validation**

#### Verify Fingerprint
```
POST /api/validate-fingerprint
Content-Type: application/json
```
**Request Body:**
```json
{
  "student_id": "A101",
  "fingerprint_quality": 85,
  "liveness_passed": true
}
```

**Response:**
```json
{
  "valid": true,
  "final_result": "VERIFIED",
  "quality_score": 85,
  "match_score": 97,
  "liveness_passed": true,
  "validation_steps": [
    {"step": "Quality Check", "status": "PASS"},
    {"step": "Feature Extraction", "status": "PASS"},
    {"step": "Template Matching", "status": "PASS"},
    {"step": "Liveness Detection", "status": "PASS"},
    {"step": "Account Status", "status": "PASS"}
  ]
}
```

---

## 🔧 Implementation Guide

### **Backend Team: Create Flask/FastAPI Server**

```python
# Example using Flask
from flask import Flask, request, jsonify
from backend.multi_factor_verifier import MultiFactorVerifier
from backend.anomaly_detector import detect_anomalies
from backend.student_database import STUDENT_DATABASE

app = Flask(__name__)
verifier = MultiFactorVerifier()

@app.route('/api/verify-attendance', methods=['POST'])
def verify_attendance():
    data = request.json
    result = verifier.verify_attendance(
        face_id=data['face_id'],
        qr_id=data['qr_id'],
        fingerprint_id=data['fingerprint_id'],
        fingerprint_quality=data['fingerprint_quality'],
        liveness_passed=data['liveness_passed']
    )
    return jsonify(result)

@app.route('/api/students/<student_id>', methods=['GET'])
def get_student(student_id):
    if student_id in STUDENT_DATABASE:
        return jsonify({
            'success': True,
            'student': STUDENT_DATABASE[student_id]
        })
    return jsonify({'success': False, 'error': 'Student not found'}), 404

if __name__ == '__main__':
    app.run(port=5000, debug=True)
```

### **Frontend Team: API Integration**

```javascript
// frontend/api-client.js
const API_BASE_URL = 'http://localhost:5000/api';

// Verify attendance
async function verifyAttendance(verificationData) {
    const response = await fetch(`${API_BASE_URL}/verify-attendance`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(verificationData)
    });
    return await response.json();
}

// Get student
async function getStudent(studentId) {
    const response = await fetch(`${API_BASE_URL}/students/${studentId}`);
    return await response.json();
}

// Detect anomalies
async function detectAnomalies(attendanceRecords) {
    const response = await fetch(`${API_BASE_URL}/detect-anomalies`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ records: attendanceRecords })
    });
    return await response.json();
}

// Usage in frontend
async function handleVerification() {
    const data = {
        qr_id: document.getElementById('qrId').value,
        face_id: document.getElementById('faceId').value,
        fingerprint_id: document.getElementById('fingerprintId').value,
        fingerprint_quality: parseInt(document.getElementById('fpQuality').value),
        liveness_passed: document.getElementById('livenessCheck').checked
    };
    
    try {
        const result = await verifyAttendance(data);
        displayResults(result);
    } catch (error) {
        console.error('Verification failed:', error);
        alert('Error connecting to backend');
    }
}
```

---

## 🚦 Current Status

### ✅ **Available Now (No Server Required)**
- Frontend can run standalone in browser
- JavaScript validation logic mirrors Python logic
- Sample data in `data/` folder for testing
- All HTML interfaces work without backend

### 🔄 **Next Integration Step**
1. Backend team creates Flask/FastAPI server
2. Backend team exposes APIs listed above
3. Frontend team replaces JavaScript logic with API calls
4. Test integration locally
5. Deploy to production

---

## 📁 File Locations

### Backend Files to Expose as APIs:
- `backend/multi_factor_verifier.py` → `/api/verify-attendance`
- `backend/anomaly_detector.py` → `/api/detect-anomalies`
- `backend/IDcard/id_card_validator.py` → `/api/validate-idcard`
- `backend/fingerprint_auth/fingerprint_validator.py` → `/api/validate-fingerprint`
- `backend/student_database.py` → `/api/students/*`

### Frontend Files to Integrate:
- `frontend/master_dashboard.html` - Main UI
- `frontend/multi_factor_tester.html` - Verification interface
- `frontend/multi_factor_logic.js` - Replace with API calls
- `frontend/dashboard.html` - Anomaly visualization

---

## 🔐 Security Considerations (Future)

1. **Authentication**: Add API key or JWT tokens
2. **CORS**: Configure Cross-Origin Resource Sharing
3. **Rate Limiting**: Prevent API abuse
4. **Input Validation**: Sanitize all inputs
5. **HTTPS**: Use encrypted connections in production
6. **Logging**: Track all API requests

---

## 🧪 Testing Strategy

### Backend Testing:
```bash
# Test endpoints with curl
curl -X POST http://localhost:5000/api/verify-attendance \
  -H "Content-Type: application/json" \
  -d '{"qr_id":"A101","face_id":"A101","fingerprint_id":"A101","fingerprint_quality":90,"liveness_passed":true}'

# Test with Python
python backend/test_multi_factor.py
```

### Frontend Testing:
```javascript
// Test API connection
fetch('http://localhost:5000/api/students/A101')
  .then(r => r.json())
  .then(data => console.log(data))
  .catch(err => console.error('Backend not running:', err));
```

---

## 📞 Communication Workflow

### Daily Sync:
1. Backend team updates API implementations
2. Frontend team reviews API documentation
3. Test integration together
4. Resolve any data format mismatches

### When Backend Makes Changes:
1. Update this API documentation
2. Notify frontend team
3. Update example requests/responses
4. Provide test endpoints

### When Frontend Needs New Data:
1. Create GitHub issue describing need
2. Backend team designs API endpoint
3. Both teams agree on JSON format
4. Backend implements, frontend integrates

---

**Last Updated:** January 16, 2026  
**Version:** 1.0  
**Status:** Ready for API Development 🚀
