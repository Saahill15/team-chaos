# Team Chaos API Server - Quick Start Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the API Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

### 3. Test the API

Open your browser and visit:
- Health Check: http://localhost:5000/api/health
- Get All Students: http://localhost:5000/api/students

### 4. Use the Frontend

Open `frontend/master_dashboard.html` in your browser. The frontend will automatically connect to the API server.

## 📋 Available API Endpoints

### Health & Status
- `GET /api/health` - Check server status

### Student Management
- `GET /api/students` - Get all students
- `GET /api/students/{id}` - Get specific student
- `GET /api/students/{id}/enrolled` - Check enrollment status

### Multi-Factor Verification
- `POST /api/verify-attendance` - Verify single attendance
- `POST /api/verify-attendance/batch` - Batch verify multiple records
- `GET /api/statistics` - Get verification statistics
- `GET /api/report` - Generate comprehensive report

### ID Card Validation
- `POST /api/validate-idcard` - Validate QR code from ID card

### Fingerprint Validation
- `POST /api/validate-fingerprint` - Validate fingerprint biometric

### Anomaly Detection
- `POST /api/detect-anomalies` - Detect anomalies in attendance records

## 🔧 Using the API from Frontend

Include the API client in your HTML:

```html
<script src="api-client.js"></script>
<script>
    // Verify attendance
    async function verifyStudent() {
        try {
            const result = await apiClient.verifyAttendance({
                qr_id: 'A101',
                face_id: 'A101',
                fingerprint_id: 'A101',
                fingerprint_quality: 85,
                liveness_passed: true
            });
            console.log('Verification result:', result);
        } catch (error) {
            console.error('Verification failed:', error);
        }
    }
</script>
```

## 🧪 Testing with curl

### Verify Attendance
```bash
curl -X POST http://localhost:5000/api/verify-attendance \
  -H "Content-Type: application/json" \
  -d '{
    "qr_id": "A101",
    "face_id": "A101",
    "fingerprint_id": "A101",
    "fingerprint_quality": 85,
    "liveness_passed": true
  }'
```

### Get All Students
```bash
curl http://localhost:5000/api/students
```

### Detect Anomalies
```bash
curl -X POST http://localhost:5000/api/detect-anomalies \
  -H "Content-Type: application/json" \
  -d '{
    "records": [
      {
        "student_id": "A101",
        "timestamp": "2026-01-16T09:00:00",
        "location": "Building A - Room 301",
        "device_id": "D1"
      }
    ]
  }'
```

## 🛠️ Development Mode

The server runs in debug mode by default, which provides:
- Auto-reload on code changes
- Detailed error messages
- CORS enabled for frontend development

## 📁 Project Structure

```
team-chaos/
├── backend/
│   ├── app.py                  # Flask API server
│   ├── requirements.txt        # Python dependencies
│   ├── multi_factor_verifier.py
│   ├── anomaly_detector.py
│   ├── student_database.py
│   ├── IDcard/
│   └── fingerprint_auth/
├── frontend/
│   ├── api-client.js           # JavaScript API client
│   ├── master_dashboard.html
│   └── multi_factor_tester.html
└── data/
    └── batch_attendance_records.json
```

## 🔍 Troubleshooting

### Port Already in Use
If port 5000 is occupied, edit `backend/app.py`:
```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

### CORS Errors
CORS is enabled by default. If you still see errors, check:
1. API server is running
2. Frontend uses correct API URL in `api-client.js`
3. Browser console for specific error messages

### Module Import Errors
Make sure you're running from the project root:
```bash
cd d:\team-chaos
python backend\app.py
```

## 📚 Documentation

- Complete API contract: `API_INTEGRATION.md`
- Project structure: `PROJECT_STRUCTURE.md`
- Testing guide: `docs/MANUAL_TESTING_GUIDE.md`
