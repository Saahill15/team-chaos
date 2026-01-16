# TESS Integration Guide
## Coordinating Analytics Module with Team Members

**Person 5 - Analytics & Reporting Module Integration**  
Last Updated: January 16, 2026

---

## 📋 Overview

This guide helps coordinate the Analytics & Reporting module (Person 5) with other team members' modules.

## 🔗 Integration Points

### 1. Integration with Person 1 (Sahil) - Facial Recognition

#### What Person 5 Needs from Person 1:
- **Facial recognition confidence scores** for each attendance record
- **Liveness detection results** (to identify potential proxy attempts)
- **Face matching metadata** (time taken, quality score, etc.)

#### Data Format Expected:
```python
{
    "student_id": "STU12345",
    "timestamp": "2026-01-16T09:30:00",
    "face_match_confidence": 0.92,  # 0.0 to 1.0
    "liveness_passed": True,
    "quality_score": 0.85,
    "verification_time_ms": 245
}
```

#### Integration Points:
```python
# In analytics.py - AnomalyDetector class
def _check_proxy_attempts(self, student_id: str, period_days: int):
    # Query facial recognition data
    # Flag records with confidence < 0.75 as suspicious
    # Cross-reference with attendance patterns
```

#### Person 1 Action Items:
- [ ] Share facial recognition API endpoint
- [ ] Provide database table schema for face recognition results
- [ ] Send confidence score calculation method
- [ ] Test integration with sample data

---

### 2. Integration with Person 2 - Database & Backend API

#### What Person 5 Needs from Person 2:
- **Database schema** for all tables
- **Database connection object** to replace `db_connection` placeholder
- **Table names and column specifications**
- **Existing API endpoints** to avoid conflicts

#### Database Tables Required:
```sql
-- Students table
students (
    student_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    department VARCHAR(50),
    year INT
)

-- Attendance records table
attendance_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20),
    course_id VARCHAR(20),
    timestamp DATETIME,
    status ENUM('Present', 'Absent', 'Late'),
    verification_method VARCHAR(50),
    confidence_score FLOAT,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
)

-- Courses table
courses (
    course_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100),
    department VARCHAR(50),
    faculty_id VARCHAR(20)
)
```

#### Integration Steps:
1. **Import database connection in analytics.py:**
```python
from database import get_db_connection, execute_query

db_connection = get_db_connection()
```

2. **Replace placeholder queries with actual SQL:**
```python
# Example in get_student_attendance_summary()
query = """
    SELECT 
        DATE(timestamp) as date,
        status,
        course_id
    FROM attendance_records
    WHERE student_id = %s
    AND timestamp BETWEEN %s AND %s
"""
records = execute_query(query, (student_id, start_date, end_date))
```

#### Person 2 Action Items:
- [ ] Share complete database schema (database/schema.sql)
- [ ] Provide database.py module with connection functions
- [ ] Create indexes for analytics queries (student_id, course_id, timestamp)
- [ ] Document existing API routes to avoid conflicts
- [ ] Set up database connection pooling for analytics queries

---

### 3. Integration with Person 3 - Biometric Authentication

#### What Person 5 Needs from Person 3:
- **Biometric verification logs** (fingerprint, ID card)
- **Multi-factor authentication results**
- **Verification success/failure rates**

#### Data Format Expected:
```python
{
    "student_id": "STU12345",
    "timestamp": "2026-01-16T09:30:00",
    "verification_methods": ["facial", "fingerprint", "id_card"],
    "methods_passed": ["facial", "fingerprint"],
    "overall_success": True,
    "verification_time": 3.2  # seconds
}
```

#### Integration in Analytics:
```python
# Enhanced anomaly detection with biometric data
def detect_multi_factor_anomalies(self):
    # Identify patterns where certain methods consistently fail
    # Flag students with high failure rates
    # Detect unusual verification patterns
```

#### Person 3 Action Items:
- [ ] Share biometric_auth.py module structure
- [ ] Provide verification results database schema
- [ ] Document authentication flow
- [ ] Test multi-factor verification integration

---

### 4. Integration with Person 4 - Frontend Dashboard

#### What Person 5 Provides to Person 4:
- **Analytics widget components** for main dashboard
- **API endpoints** for real-time metrics
- **Chart.js visualization code** (can be reused)

#### Shared Components:
```javascript
// Reusable metric card component
<div class="metric-card">
    <div class="metric-icon">📊</div>
    <div class="metric-info">
        <h3>Today's Attendance</h3>
        <p class="metric-value" id="todayAttendance">-</p>
    </div>
</div>
```

#### Integration Points:
1. **Embed analytics widgets in main dashboard:**
   - Today's attendance summary
   - Student quick search
   - Recent anomaly alerts

2. **Link dashboards:**
```html
<!-- In Person 4's main dashboard -->
<a href="/analytics" class="nav-link">📊 Analytics Dashboard</a>
```

3. **Shared CSS/JS:**
   - Copy metric card styles from analytics.css
   - Reuse Chart.js configurations
   - Share API calling functions

#### Person 4 Action Items:
- [ ] Review analytics dashboard UI (frontend/analytics.html)
- [ ] Integrate analytics widgets into main dashboard
- [ ] Ensure consistent styling across dashboards
- [ ] Add navigation between dashboards
- [ ] Test responsive design on both dashboards

---

## 🚀 Integration Workflow

### Phase 1: Database Integration (Week 1)
**Primary: Person 2 & Person 5**

1. Person 2 shares database schema
2. Person 5 updates analytics.py with real queries
3. Test database connectivity
4. Optimize slow queries with indexes

### Phase 2: Biometric Data Integration (Week 2)
**Primary: Person 1, Person 3, & Person 5**

1. Person 1 & 3 share biometric result formats
2. Person 5 updates anomaly detection logic
3. Test with sample biometric data
4. Calibrate confidence thresholds

### Phase 3: API Integration (Week 3)
**Primary: Person 2 & Person 5**

1. Merge routes.py files
2. Test all API endpoints
3. Add authentication middleware
4. Document complete API

### Phase 4: Frontend Integration (Week 4)
**Primary: Person 4 & Person 5**

1. Merge dashboard styles
2. Add analytics widgets to main dashboard
3. Test navigation flow
4. Mobile responsiveness testing

---

## 📡 API Endpoint Coordination

### Person 5's Analytics Endpoints:
- `GET /api/analytics/*` - All analytics endpoints
- `GET /api/analytics/reports/*` - Report generation

### Ensure No Conflicts With:
- Person 2's attendance marking endpoints
- Person 1's facial recognition test endpoints
- Person 3's biometric verification endpoints

### Suggested URL Structure:
```
/api/
├── health                    # Person 2
├── auth/                    # Person 2
│   ├── login
│   └── logout
├── attendance/              # Person 2
│   ├── mark
│   └── verify
├── face/                    # Person 1
│   ├── register
│   └── recognize
├── biometric/              # Person 3
│   ├── fingerprint
│   └── id-card
└── analytics/              # Person 5 ✅
    ├── overview
    ├── student/<id>
    ├── course/<id>
    ├── anomalies
    └── reports/
```

---

## 🧪 Testing Integration

### 1. Database Connection Test
```python
# test_database_integration.py
from analytics import AttendanceAnalytics
from database import get_db_connection

def test_analytics_database():
    db = get_db_connection()
    analytics = AttendanceAnalytics(db)
    
    # Test with real student ID from database
    result = analytics.get_student_attendance_summary("STU10001")
    assert result is not None
    assert 'attendance_percentage' in result
    print("✅ Database integration working!")
```

### 2. API Integration Test
```bash
# Test analytics endpoints
curl http://localhost:5000/api/analytics/overview
curl http://localhost:5000/api/analytics/student/STU10001
curl http://localhost:5000/api/analytics/anomalies
```

### 3. Frontend Integration Test
- [ ] Open main dashboard
- [ ] Click analytics link
- [ ] Verify data loads
- [ ] Test navigation back
- [ ] Check mobile view

---

## 📞 Communication Protocol

### Daily Standup Topics:
- Integration blockers
- Completed integration points
- Next day's integration tasks
- API changes that affect other modules

### Code Review Process:
1. Create feature branch: `feature/analytics-{module}-integration`
2. Make integration changes
3. Test locally with both modules
4. Create pull request with integration checklist
5. Request review from relevant team member
6. Merge after approval

### Integration Checklist Template:
```markdown
## Integration PR: Analytics ↔️ [Module Name]

### Changes Made:
- [ ] Updated database queries
- [ ] Added new API endpoints
- [ ] Modified data formats
- [ ] Updated documentation

### Testing Done:
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] No breaking changes to other modules

### Requires Review From:
- [ ] @Person2 (if database changes)
- [ ] @Person1 (if facial recognition integration)
- [ ] @Person3 (if biometric integration)
- [ ] @Person4 (if frontend changes)
```

---

## 🔧 Quick Reference

### Person 5 (Analytics) Module Files:
```
backend/src/
├── analytics.py          # Core analytics engine
├── routes.py            # Analytics API endpoints
└── sample_data.py       # Test data generator

frontend/
├── analytics.html       # Analytics dashboard
├── css/analytics.css    # Dashboard styles
└── js/analytics.js      # Dashboard logic
```

### Dependencies Between Modules:
```
Person 5 (Analytics) depends on:
├── Person 2: Database connection, schema
├── Person 1: Facial recognition confidence scores
└── Person 3: Biometric verification data

Person 5 (Analytics) provides to:
├── Person 4: Dashboard widgets, chart components
└── All: Analytics API endpoints, reports
```

---

## 🎯 Integration Milestones

- [ ] Week 1: Database schema received from Person 2
- [ ] Week 1: Analytics queries tested with real database
- [ ] Week 2: Facial recognition data integration complete
- [ ] Week 2: Biometric data integration complete
- [ ] Week 3: All API endpoints tested and documented
- [ ] Week 3: Analytics dashboard linked to main dashboard
- [ ] Week 4: End-to-end testing complete
- [ ] Week 4: Performance optimization done

---

## 📚 Additional Resources

- [Backend API Documentation](backend/ANALYTICS_README.md)
- [Main Project README](README.md)
- [Sample Data Generator](backend/src/sample_data.py)

---

## 🆘 Troubleshooting Integration Issues

### Issue: Database connection fails
**Solution:** Check with Person 2 for correct credentials in .env file

### Issue: Confidence scores not matching expected format
**Solution:** Coordinate with Person 1 on data format standardization

### Issue: API endpoint conflicts
**Solution:** Review URL structure with Person 2, use namespacing

### Issue: Dashboard styling inconsistent
**Solution:** Work with Person 4 to create shared CSS variables

---

**For integration questions, contact Person 5 or create an issue in the project repository.**
