# TESS
## Team Chaos - Intelligent Attendance Management System

### Team Members & Responsibilities

1. **Sahil** - Facial Recognition Module
   - DeepFace & OpenCV integration
   - Liveness detection
   - Proxy attendance prevention

2. **Person 2** - Database & Backend API
   - MySQL schema design
   - Flask/Django REST API
   - Attendance records storage & retrieval

3. **Person 3** - ID Card & Fingerprint Authentication
   - ID card validation (simulated)
   - Fingerprint biometric workflows (simulated)
   - Multi-factor verification logic

4. **Person 4** - Frontend Dashboard
   - HTML/CSS/JS interface
   - Student attendance marking UI
   - Faculty dashboard

5. **Person 5** - Analytics & Reporting
   - Attendance dashboards
   - Anomaly detection
   - Report generation
   - Analytics engine

### Tech Stack
- **Backend:** Python (Flask/Django)
- **Frontend:** HTML, CSS, JavaScript
- **Database:** MySQL
- **Biometrics:** DeepFace, OpenCV
- **Analytics:** Pandas, NumPy, Scikit-learn, Matplotlib
- **Additional:** SQLAlchemy, JWT authentication, Chart.js

### Project Structure
```
team-chaos/
├── backend/
│   ├── src/
│   │   ├── main.py              # Main Flask application
│   │   ├── config.py            # Configuration settings
│   │   ├── facial_recognition.py   # Person 1 - Sahil
│   │   ├── biometric_auth.py    # Person 3
│   │   ├── database.py          # Person 2
│   │   ├── routes.py            # Person 2, 5
│   │   └── analytics.py         # Person 5 - Analytics Engine
│   ├── requirements.txt         # Python dependencies
│   ├── .env                     # Environment variables
│   └── ANALYTICS_README.md      # Analytics module documentation
├── frontend/
│   ├── index.html               # Person 4 - Main dashboard
│   ├── analytics.html           # Person 5 - Analytics dashboard
│   ├── css/
│   │   ├── style.css           # Person 4
│   │   └── analytics.css       # Person 5
│   ├── js/
│   │   ├── script.js           # Person 4
│   │   └── analytics.js        # Person 5
│   └── assets/
├── database/
│   └── schema.sql              # Person 2 - Database schema
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- Node.js (for frontend dependencies)
- Git

### 1. Clone Repository
```bash
git clone <repository-url>
cd team-chaos
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Configure Environment Variables
Create a `.env` file in the `backend` directory:
```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_NAME=tess_attendance
DB_USER=root
DB_PASSWORD=your_password

# JWT Configuration
JWT_SECRET_KEY=your_secret_key_here
JWT_ACCESS_TOKEN_EXPIRES=3600

# Analytics Configuration
ATTENDANCE_THRESHOLD=75.0
ANOMALY_DETECTION_ENABLED=True
REPORT_STORAGE_PATH=./reports

# Flask Configuration
FLASK_APP=src.main
FLASK_ENV=development
FLASK_DEBUG=True
```

#### Initialize Database
```bash
# Create database
mysql -u root -p < database/schema.sql

# Run migrations (if using Flask-Migrate)
flask db upgrade
```

#### Run Backend Server
```bash
cd backend
python -m flask run
# Server will start at http://localhost:5000
```

### 3. Frontend Setup

#### Open Frontend
Simply open the HTML files in a browser:
```bash
# Main dashboard (Person 4)
open frontend/index.html

# Analytics dashboard (Person 5)
open frontend/analytics.html
```

Or use a simple HTTP server:
```bash
cd frontend
python -m http.server 8000
# Open http://localhost:8000
```

### 4. Testing the System

#### Test Analytics Module (Person 5)
```bash
# Test analytics functions
python backend/src/analytics.py

# Test API endpoints
curl http://localhost:5000/api/health
curl http://localhost:5000/api/analytics/overview
```

#### Access Dashboards
- Main Dashboard: `http://localhost:8000/index.html`
- Analytics Dashboard: `http://localhost:8000/analytics.html`

## Module-Specific Setup

### Person 1 (Sahil) - Facial Recognition
```bash
# Install additional dependencies
pip install deepface opencv-python

# Test facial recognition
python backend/src/facial_recognition.py
```

### Person 2 - Database & Backend API
```bash
# Run database migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Test database connection
python backend/src/database.py
```

### Person 3 - Biometric Authentication
```bash
# Test biometric auth module
python backend/src/biometric_auth.py
```

### Person 4 - Frontend Dashboard
```bash
# Install frontend dependencies (if using npm)
cd frontend
npm install

# Build assets (if needed)
npm run build
```

### Person 5 - Analytics & Reporting ✅
```bash
# Install analytics dependencies
pip install pandas numpy matplotlib seaborn scikit-learn reportlab

# Test analytics module
python backend/src/analytics.py

# Run analytics tests
pytest backend/src/test_analytics.py

# Start analytics dashboard
open frontend/analytics.html
```

## API Documentation

### Base URL
```
http://localhost:5000/api
```

### Authentication
All endpoints (except `/health`) require JWT authentication:
```bash
Authorization: Bearer YOUR_JWT_TOKEN
```

### Analytics Endpoints (Person 5)

#### Get Analytics Overview
```http
GET /api/analytics/overview
```

#### Get Student Analytics
```http
GET /api/analytics/student/{student_id}
Query Params: start_date, end_date
```

#### Get Course Analytics
```http
GET /api/analytics/course/{course_id}
Query Params: start_date, end_date
```

#### Get At-Risk Students
```http
GET /api/analytics/at-risk-students
Query Params: threshold (default: 75.0), period_days (default: 30)
```

#### Detect Anomalies
```http
GET /api/analytics/anomalies
POST /api/analytics/anomalies/scan
```

#### Generate Reports
```http
GET /api/analytics/reports/student/{student_id}?format=pdf
GET /api/analytics/reports/course/{course_id}?format=csv
GET /api/analytics/reports/defaulters?threshold=75
GET /api/analytics/reports/weekly?department_id=CS
```

See [ANALYTICS_README.md](backend/ANALYTICS_README.md) for complete analytics documentation.

## Features

### ✅ Implemented (Person 5)
- ✅ Analytics engine with comprehensive metrics
- ✅ Anomaly detection system
- ✅ Report generation (JSON, CSV, PDF)
- ✅ Interactive analytics dashboard
- ✅ Real-time attendance trends
- ✅ At-risk student identification
- ✅ Security alerts and monitoring
- ✅ RESTful API endpoints

### 🚧 In Progress (Other Team Members)
- 🚧 Facial recognition module (Person 1)
- 🚧 Database schema and API (Person 2)
- 🚧 Biometric authentication (Person 3)
- 🚧 Main student/faculty dashboard (Person 4)

## Development Guidelines

### Code Style
- Python: Follow PEP 8
- JavaScript: Use ES6+ features
- HTML/CSS: Follow BEM naming convention

### Git Workflow
```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Commit changes
git add .
git commit -m "Description of changes"

# Push to remote
git push origin feature/your-feature-name

# Create pull request
```

### Testing
```bash
# Run Python tests
pytest backend/

# Run specific test file
pytest backend/src/test_analytics.py

# With coverage
pytest --cov=backend/src
```

## Troubleshooting

### Common Issues

**Database Connection Error**
```bash
# Check MySQL is running
sudo systemctl status mysql

# Test connection
mysql -u root -p

# Verify credentials in .env file
```

**Port Already in Use**
```bash
# Find process using port 5000
lsof -i :5000

# Kill process
kill -9 <PID>
```

**Missing Dependencies**
```bash
# Reinstall all dependencies
pip install -r backend/requirements.txt --force-reinstall
```

**Analytics Dashboard Not Loading**
- Verify Flask server is running
- Check browser console for errors
- Ensure CORS is enabled in Flask
- Verify Chart.js CDN is accessible

## Team Coordination

### Communication
- Daily standups: 10:00 AM
- Code reviews: Required for all PRs
- Integration testing: Weekly

### Milestones
- [x] Week 1: Project setup and module planning
- [x] Week 2: Individual module development
- [ ] Week 3: Module integration
- [ ] Week 4: Testing and refinement
- [ ] Week 5: Documentation and deployment

## Deployment

### Production Deployment
```bash
# Set production environment
export FLASK_ENV=production

# Use production database
# Update .env with production credentials

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.src.main:app
```

### Docker Deployment (Optional)
```bash
# Build image
docker build -t tess-attendance .

# Run container
docker run -p 5000:5000 tess-attendance
```

## Contributing

Each team member is responsible for:
1. Implementing their assigned module
2. Writing tests for their code
3. Documenting their APIs and functions
4. Integrating with other modules
5. Code reviews for team members

## License

This project is developed as part of an academic assignment.
© 2026 Team Chaos - All Rights Reserved

## Contact

- **Project Lead:** [Name]
- **Sahil (Person 1):** Facial Recognition
- **Person 2:** Database & API
- **Person 3:** Biometric Auth
- **Person 4:** Frontend Dashboard
- **Person 5:** Analytics & Reporting ✅

---

**Last Updated:** January 16, 2026
**Status:** Person 5 Analytics Module - Complete ✅
