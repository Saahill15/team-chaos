# Team Chaos - Backend-Frontend Integration Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         FRONTEND TEAM (Browser)                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐     │
│  │ Master Dashboard │  │ API Tester       │  │ Multi-Factor UI  │     │
│  │ master_dashboard │  │ api_tester.html  │  │ multi_factor_    │     │
│  │ .html            │  │                  │  │ tester.html      │     │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘     │
│           │                     │                     │                 │
│           └─────────────────────┼─────────────────────┘                 │
│                                 │                                       │
│                    ┌────────────▼─────────────┐                        │
│                    │   api-client.js          │                        │
│                    │  JavaScript API Library  │                        │
│                    │  - verifyAttendance()    │                        │
│                    │  - validateIDCard()      │                        │
│                    │  - detectAnomalies()     │                        │
│                    └────────────┬─────────────┘                        │
│                                 │                                       │
└─────────────────────────────────┼───────────────────────────────────────┘
                                  │
                    HTTP REST API │ (JSON)
                                  │
                    ┌─────────────▼─────────────┐
                    │  localhost:5000           │
                    │  CORS Enabled             │
                    └─────────────┬─────────────┘
                                  │
┌─────────────────────────────────▼───────────────────────────────────────┐
│                       BACKEND TEAM (Python/Flask)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│                    ┌────────────────────────┐                           │
│                    │   app.py               │                           │
│                    │   Flask API Server     │                           │
│                    │   11 REST Endpoints    │                           │
│                    └──┬──────────────────┬──┘                           │
│                       │                  │                               │
│       ┌───────────────┼──────────────────┼──────────────┐               │
│       │               │                  │              │               │
│   ┌───▼───┐      ┌───▼────┐      ┌──────▼──────┐  ┌───▼────┐          │
│   │ Multi │      │ Anomaly│      │   Student   │  │ Factor │          │
│   │ Factor│      │Detector│      │  Database   │  │Validators│        │
│   │Verifier      │        │      │             │  │        │          │
│   └───┬───┘      └────────┘      └─────────────┘  └───┬────┘          │
│       │                                                │                │
│       │          ┌─────────────────────────────────────┤                │
│       │          │                                     │                │
│   ┌───▼──────┐   │   ┌──────────────────┐    ┌────────▼──────────┐    │
│   │ IDcard/  │   │   │ fingerprint_auth/│    │                   │    │
│   │ ├─id_card_│  │   │ ├─fingerprint_   │    │  Risk Scoring     │    │
│   │ │validator│  │   │ │  validator.py  │    │  Identity Check   │    │
│   │ └─QR Code│   │   │ └─Biometric      │    │  Status Validation│    │
│   │   4 Steps│   │   │   5 Steps        │    │                   │    │
│   └──────────┘   │   └──────────────────┘    └───────────────────┘    │
│                  │                                                      │
│                  │   ┌──────────────────────────────────┐              │
│                  └───►  student_database.py             │              │
│                      │  20 Enrolled Students            │              │
│                      │  1 Suspended (A108)              │              │
│                      └──────────────────────────────────┘              │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                           DATA LAYER                                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│   ┌─────────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│   │ batch_attendance_   │  │ sample_input.json│  │ detected_        │ │
│   │ records.json        │  │                  │  │ anomalies.json   │ │
│   │ 15 test scenarios   │  │ Anomaly samples  │  │ Output examples  │ │
│   └─────────────────────┘  └──────────────────┘  └──────────────────┘ │
│                                                                           │
└───────────────────────────────────────────────────────────────────────────┘
```

## API Flow Examples

### 1. Multi-Factor Attendance Verification

```
Frontend                API Server              Backend Logic
   │                        │                         │
   │  POST /api/verify-     │                         │
   │  attendance            │                         │
   ├───────────────────────>│                         │
   │  {                     │                         │
   │    qr_id: "A101",      │   multi_factor_         │
   │    face_id: "A101",    │   verifier.verify_      │
   │    fingerprint_id:     │   attendance()          │
   │    "A101",             ├────────────────────────>│
   │    quality: 85,        │                         │
   │    liveness: true      │     ┌──Step 1──────┐   │
   │  }                     │     │ID Card Valid?│   │
   │                        │     └──────┬───────┘   │
   │                        │     ┌──Step 2──────┐   │
   │                        │     │Face Match?   │   │
   │                        │     └──────┬───────┘   │
   │                        │     ┌──Step 3──────┐   │
   │                        │     │Fingerprint?  │   │
   │                        │     └──────┬───────┘   │
   │                        │     ┌──Step 4──────┐   │
   │                        │     │Risk Score    │   │
   │                        │     └──────┬───────┘   │
   │                        │            │           │
   │                        │<───────────┘           │
   │  {                     │                         │
   │    success: true,      │                         │
   │    result: {           │                         │
   │      verified: true,   │                         │
   │      risk_score: 0,    │                         │
   │      student_id: "A101"│                         │
   │    }                   │                         │
   │  }                     │                         │
   │<───────────────────────┤                         │
   │                        │                         │
```

### 2. Anomaly Detection

```
Frontend                API Server              Backend Logic
   │                        │                         │
   │  POST /api/detect-     │                         │
   │  anomalies             │                         │
   ├───────────────────────>│                         │
   │  {                     │                         │
   │    records: [...]      │   detect_anomalies()    │
   │  }                     ├────────────────────────>│
   │                        │                         │
   │                        │     Apply 5 Rules:      │
   │                        │     1. Rapid succession │
   │                        │     2. Device hopping   │
   │                        │     3. Impossible travel│
   │                        │     4. Pattern anomaly  │
   │                        │     5. Unusual hours    │
   │                        │            │           │
   │                        │<───────────┘           │
   │  {                     │                         │
   │    anomalies: [...],   │                         │
   │    risk_scores: [...]  │                         │
   │  }                     │                         │
   │<───────────────────────┤                         │
   │                        │                         │
```

## Team Communication Protocol

### Backend Team Exposes:
- ✅ REST API endpoints (11 total)
- ✅ JSON request/response formats
- ✅ Error codes and messages
- ✅ API documentation
- ✅ Test data samples

### Frontend Team Consumes:
- ✅ API client library (`api-client.js`)
- ✅ Async/await API calls
- ✅ Error handling and retry logic
- ✅ Loading states and user feedback
- ✅ Data visualization

## Security & Performance

### Implemented:
- ✅ CORS enabled for cross-origin requests
- ✅ JSON schema validation
- ✅ Error handling and logging
- ✅ Debug mode for development

### Future Enhancements:
- 🔜 Authentication tokens (JWT)
- 🔜 Rate limiting
- 🔜 Request validation middleware
- 🔜 Database persistence (SQLite/PostgreSQL)
- 🔜 Caching layer (Redis)
- 🔜 API versioning (/api/v1/)

## Deployment Options

### Development (Current):
```bash
# Backend
cd backend && python app.py
# Frontend
Start-Process frontend/api_tester.html
```

### Production (Future):
```bash
# Backend with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app

# Frontend with Nginx
nginx -c nginx.conf
```

## File Dependencies

```
app.py
  ├── multi_factor_verifier.py
  │   ├── student_database.py
  │   ├── IDcard/id_card_validator.py
  │   │   └── student_database.py
  │   └── fingerprint_auth/fingerprint_validator.py
  │       └── student_database.py
  ├── anomaly_detector.py
  └── flask, flask_cors (external)

api-client.js
  └── fetch API (browser built-in)
```

## Quick Commands Reference

```bash
# Start API Server
cd backend
python app.py

# Test API with curl
curl http://localhost:5000/api/health

# Install dependencies
pip install -r backend/requirements.txt

# Run all tests
python backend/test_multi_factor.py

# Open API tester
Start-Process frontend/api_tester.html
```
