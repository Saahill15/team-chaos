# TESS Analytics & Reporting Module
**Person 5 - Analytics & Reporting**

## Overview
This module provides comprehensive analytics, anomaly detection, and reporting capabilities for the TESS attendance management system.

## Features

### 1. **Analytics Engine** (`analytics.py`)
- **Student Analytics**: Individual student attendance tracking and analysis
- **Course Analytics**: Course-wise attendance statistics and trends
- **Department Reports**: Department-level comprehensive reporting
- **Attendance Trends**: Time-series analysis of attendance patterns
- **At-Risk Student Identification**: Automatic detection of students below threshold

### 2. **Anomaly Detection**
- **Proxy Attendance Detection**: Identifies potential fraudulent attendance attempts
- **Pattern Analysis**: Detects unusual attendance patterns (sudden drops, consistent late arrivals)
- **Security Alerts**: Real-time alerts for suspicious activities
- **Confidence Scoring**: Evaluates biometric verification confidence levels

### 3. **Report Generation**
- **Multiple Formats**: JSON, CSV, and PDF report generation
- **Customizable Reports**: Student, course, department, and defaulter reports
- **Weekly Summaries**: Automated weekly attendance summaries
- **Anomaly Reports**: Comprehensive security and anomaly reports

### 4. **Interactive Dashboard** (`frontend/analytics.html`)
- **Overview Dashboard**: Real-time system-wide metrics
- **Student Analytics**: Detailed student attendance analysis
- **Course Analytics**: Course performance tracking
- **Anomaly Detection View**: Security alerts and anomaly visualization
- **Report Generator**: Easy-to-use report generation interface

## File Structure

```
backend/src/
└── analytics.py          # Core analytics engine

frontend/
├── analytics.html        # Analytics dashboard UI
├── css/
│   └── analytics.css    # Dashboard styling
└── js/
    └── analytics.js     # Dashboard functionality
```

## API Endpoints

### Analytics Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/overview` | Get system-wide analytics overview |
| GET | `/api/analytics/student/<id>` | Get student-specific analytics |
| GET | `/api/analytics/course/<id>` | Get course-specific analytics |
| GET | `/api/analytics/trends` | Get attendance trends |
| GET | `/api/analytics/at-risk-students` | Get list of at-risk students |
| GET | `/api/analytics/department/<id>` | Get department analytics |

### Anomaly Detection Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/anomalies` | Get all detected anomalies |
| GET | `/api/analytics/anomalies/student/<id>` | Get student-specific anomalies |
| GET | `/api/analytics/anomalies/course/<id>` | Get course-specific anomalies |
| POST | `/api/analytics/anomalies/scan` | Trigger anomaly detection scan |

### Report Generation Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/reports/student/<id>` | Generate student report |
| GET | `/api/analytics/reports/course/<id>` | Generate course report |
| GET | `/api/analytics/reports/defaulters` | Generate defaulters list |
| GET | `/api/analytics/reports/weekly` | Generate weekly summary |

## Usage Examples

### 1. Get Student Analytics
```python
from analytics import AttendanceAnalytics

analytics = AttendanceAnalytics(db_connection)
summary = analytics.get_student_attendance_summary("STU12345")
print(f"Attendance: {summary['attendance_percentage']}%")
```

### 2. Detect Anomalies
```python
from analytics import AnomalyDetector

detector = AnomalyDetector(db_connection)
anomalies = detector.detect_attendance_anomalies("STU12345", period_days=30)

for anomaly in anomalies:
    print(f"Alert: {anomaly['type']} - {anomaly['description']}")
```

### 3. Generate Reports
```python
from analytics import AttendanceAnalytics, AnomalyDetector, ReportGenerator

analytics = AttendanceAnalytics(db_connection)
detector = AnomalyDetector(db_connection)
generator = ReportGenerator(analytics, detector)

# Generate PDF report
report = generator.generate_student_report("STU12345", format="pdf")
```

### 4. API Request Examples

**Get Student Analytics:**
```bash
curl -X GET http://localhost:5000/api/analytics/student/STU12345 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Generate Weekly Report:**
```bash
curl -X GET http://localhost:5000/api/analytics/reports/weekly?format=pdf \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Scan for Anomalies:**
```bash
curl -X POST http://localhost:5000/api/analytics/anomalies/scan \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Dashboard Features

### Overview Tab
- Total students, courses, and average attendance
- Real-time attendance trend graph
- Attendance distribution pie chart
- Recent activity feed

### Student Analytics Tab
- Search by student ID or name
- Individual attendance summary
- Weekly attendance trends
- Course-wise performance
- Detailed attendance records table

### Course Analytics Tab
- Course selection and analysis
- Session-wise attendance tracking
- Student performance distribution
- Defaulter identification

### Anomaly Detection Tab
- Real-time security alerts
- Critical, warning, and informational anomalies
- Anomaly filtering and management
- Quick action buttons

### Reports Tab
- Generate various report types
- Multiple format options (PDF, CSV, JSON)
- Customizable parameters
- Recent reports history

## Configuration

### Environment Variables
```env
# Database
DB_HOST=localhost
DB_PORT=3306
DB_NAME=tess_attendance
DB_USER=root
DB_PASSWORD=your_password

# Analytics Settings
ATTENDANCE_THRESHOLD=75.0
ANOMALY_DETECTION_ENABLED=True
REPORT_STORAGE_PATH=/reports

# API Settings
API_BASE_URL=http://localhost:5000/api
JWT_SECRET_KEY=your_secret_key
```

## Dependencies

Key Python packages:
- `pandas` - Data processing and analysis
- `numpy` - Numerical computations
- `matplotlib`, `seaborn`, `plotly` - Data visualization
- `scikit-learn` - Machine learning for anomaly detection
- `reportlab` - PDF report generation
- `Flask` - Web framework

See `requirements.txt` for complete list.

## Integration with Other Modules

### With Facial Recognition (Person 1)
- Receives facial recognition confidence scores
- Uses for proxy detection and verification

### With Database (Person 2)
- Queries attendance records from MySQL
- Stores analysis results and anomaly reports

### With Biometric Auth (Person 3)
- Integrates multi-factor verification data
- Analyzes authentication patterns

### With Frontend Dashboard (Person 4)
- Provides data for main dashboard
- Shares visualization components

## Testing

Run tests with:
```bash
pytest backend/src/test_analytics.py
```

## Performance Considerations

- **Caching**: Implements caching for frequently accessed analytics
- **Async Processing**: Heavy computations run asynchronously
- **Database Indexing**: Optimized queries with proper indexes
- **Batch Processing**: Reports generated in batch for efficiency

## Future Enhancements

1. **Machine Learning Models**: Advanced prediction models for attendance forecasting
2. **Real-time Streaming**: Live dashboard updates using WebSockets
3. **Export Templates**: Customizable report templates
4. **Email Integration**: Automatic report distribution
5. **Mobile App**: Analytics dashboard mobile application
6. **Advanced Visualizations**: 3D charts and interactive graphs

## Troubleshooting

### Common Issues

**Issue: Reports not generating**
- Check database connection
- Verify sufficient data exists for reporting period
- Check file permissions for report storage

**Issue: Anomalies not detected**
- Verify anomaly detection is enabled
- Check threshold configurations
- Ensure sufficient historical data

**Issue: Dashboard not loading**
- Verify Flask server is running
- Check CORS configuration
- Ensure all frontend files are properly linked

## Contributing

When adding new analytics features:
1. Update `analytics.py` with new functions
2. Add corresponding API endpoints in `routes.py`
3. Update dashboard UI if needed
4. Add tests for new functionality
5. Update this documentation

## Contact

**Person 5 - Analytics & Reporting**
- Module: Analytics Engine, Anomaly Detection, Reports
- Email: person5@teamchaos.com

## License

Part of TESS - Team Chaos Attendance Management System
