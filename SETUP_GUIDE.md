# 🚀 Setup Guide - Multi-Factor Attendance System

Complete installation and setup guide for TESS (Total Enrollment Security System)

---

## 📋 Prerequisites

### System Requirements
- **Operating System**: macOS, Linux, or Windows
- **Python**: 3.8 or higher
- **MySQL**: 5.7 or higher (running on port 3307)
- **Webcam**: Required for facial recognition
- **RAM**: Minimum 4GB
- **Storage**: 500MB free space

### Software Dependencies
- Git (for cloning)
- pip (Python package manager)
- MySQL Server
- Modern web browser (Chrome, Firefox, Safari, or Edge)

---

## 🔧 Installation Steps

### Step 1: Clone or Download the Project

```bash
# If using Git
git clone <repository-url>
cd MERGED_PROJECT

# Or download and extract the ZIP file
```

### Step 2: Set Up MySQL Database

**Start MySQL Server** (if not running):
```bash
# macOS (using Homebrew)
brew services start mysql

# Linux
sudo systemctl start mysql

# Windows
net start MySQL
```

**Create Database and Tables**:
```bash
# Connect to MySQL
mysql -u root -p -P 3307

# Create database
CREATE DATABASE tess_db;
USE tess_db;

# Create students table
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    department VARCHAR(50),
    year INT,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

# Create fingerprints table
CREATE TABLE fingerprints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    template BLOB NOT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

# Create attendance table
CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'present',
    method VARCHAR(50) DEFAULT 'kiosk',
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

# Create facial_scans table
CREATE TABLE facial_scans (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    encoding BLOB NOT NULL,
    image_path VARCHAR(255),
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

# Exit MySQL
EXIT;
```

### Step 3: Install Python Dependencies

```bash
# Navigate to project directory
cd MERGED_PROJECT

# Install required packages
pip3 install -r requirements.txt

# Or install manually
pip3 install flask flask-cors opencv-python mysql-connector-python pillow numpy scikit-learn
```

### Step 4: Configure Database Connection

The system is pre-configured for:
- **Host**: localhost
- **Port**: 3307
- **User**: root
- **Password**: (empty)
- **Database**: tess_db

If your MySQL setup is different, update the connection settings in:
- `attendance_app.py` (lines with `mysql.connector.connect`)
- `backend/src/database.py`

### Step 5: Train Facial Recognition Model (Optional)

If you want to use facial recognition:

```bash
# Add student photos to dataset/
mkdir -p dataset/A101
# Place multiple photos of student A101 in this folder

# Train the model
cd backend
python3 model.py
```

---

## ▶️ Running the Application

### Method 1: Using Shell Script (Recommended)

```bash
# Make script executable
chmod +x run_attendance_app.sh

# Run the application
./run_attendance_app.sh
```

### Method 2: Using Python Directly

```bash
# Start the server
python3 attendance_app.py

# Server will start on http://localhost:8080
```

### Method 3: Background Process

```bash
# Run in background
python3 attendance_app.py &

# Check if running
ps aux | grep attendance_app.py

# Stop server
pkill -f attendance_app.py
```

---

## 🌐 Accessing the System

Once the server is running, open your browser:

### For Students
- **Kiosk**: http://localhost:8080/kiosk
- **Student Portal**: http://localhost:8080/frontend/student-portal.html
- **Registration**: http://localhost:8080/frontend/student-registration.html

### For Faculty
- **Faculty Portal**: http://localhost:8080/frontend/faculty-portal.html
- **Analytics Dashboard**: http://localhost:8080/frontend/analytics.html

### For Administrators
- **Admin Dashboard**: http://localhost:8080/frontend/admin-dashboard.html

---

## 👤 Adding Your First Student

### Option 1: Via Web Interface

1. Open http://localhost:8080/frontend/student-registration.html
2. Fill in student details
3. Upload photo for facial recognition
4. Submit the form

### Option 2: Via MySQL

```sql
USE tess_db;

INSERT INTO students (student_id, name, email, department, year, phone)
VALUES ('A101', 'John Doe', 'john@example.com', 'CSE', 2, '1234567890');

-- Add fingerprint (simple hash for demo)
INSERT INTO fingerprints (student_id, template)
VALUES ('A101', 'FP_72ac4270');
```

### Option 3: Using API

```bash
curl -X POST http://localhost:8080/api/register-student \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "A101",
    "name": "John Doe",
    "email": "john@example.com",
    "department": "CSE",
    "year": 2,
    "phone": "1234567890"
  }'
```

---

## 🧪 Testing the System

### Run Automated Tests

```bash
# Test all endpoints
python3 test_system.py

# Test attendance functionality
python3 test_attendance.py
```

### Manual Testing

1. **Register a student** (see above)
2. **Mark attendance via kiosk**:
   - Go to http://localhost:8080/kiosk
   - Scan QR code or enter Student ID
   - Capture face photo
   - Enter fingerprint code (e.g., "sahil123" for demo)
3. **View attendance**:
   - Open Faculty Portal
   - Check today's attendance records
4. **View analytics**:
   - Open Analytics Dashboard
   - See real-time statistics and charts

---

## 🔒 Security Configuration

### Enable Authentication (Optional)

To enable MFA authentication, update these files:
- `frontend/faculty-portal.html` - Remove `checkAuth()` bypass
- `frontend/admin-dashboard.html` - Remove `checkAuth()` bypass

### Change Database Password

```sql
-- In MySQL
ALTER USER 'root'@'localhost' IDENTIFIED BY 'your_new_password';
FLUSH PRIVILEGES;
```

Then update the password in Python files:
```python
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='your_new_password',  # Update this
    database='tess_db',
    port=3307
)
```

---

## 🐛 Troubleshooting

### Port 8080 Already in Use

```bash
# Find process using port 8080
lsof -ti :8080

# Kill the process
kill -9 $(lsof -ti :8080)
```

### MySQL Connection Failed

```bash
# Check if MySQL is running
ps aux | grep mysql

# Start MySQL
brew services start mysql  # macOS
sudo systemctl start mysql  # Linux
```

### Camera Not Working

- Check browser permissions (allow camera access)
- Ensure no other application is using the camera
- Try a different browser

### Import Errors

```bash
# Reinstall dependencies
pip3 install --upgrade -r requirements.txt

# Check Python version
python3 --version  # Should be 3.8+
```

### Database Tables Missing

Run the CREATE TABLE commands from Step 2 again.

---

## 📁 Project Structure

```
MERGED_PROJECT/
├── attendance_app.py          # Main server application
├── app.py                     # Desktop CV2 app
├── requirements.txt           # Python dependencies
├── test_system.py            # System tests
├── test_attendance.py        # Attendance tests
├── README.md                 # Project overview
├── SETUP_GUIDE.md           # This file
├── QUICK_START.md           # Quick start guide
├── GITHUB_READY.md          # GitHub submission checklist
├── backend/                  # Backend logic
│   ├── model.py             # Facial recognition model
│   ├── src/
│   │   └── database.py      # Database operations
│   └── requirements.txt
├── frontend/                 # Web interfaces
│   ├── faculty-portal.html
│   ├── analytics.html
│   ├── admin-dashboard.html
│   ├── student-portal.html
│   ├── student-registration.html
│   └── js/
│       └── analytics.js
├── kiosk/                    # Attendance kiosk
│   ├── index.html
│   ├── modal.js
│   └── style.css
├── dataset/                  # Training images
└── docs/                     # Additional documentation
```

---

## 🚀 Next Steps

After successful setup:

1. ✅ Register multiple students
2. ✅ Test attendance marking via kiosk
3. ✅ Explore faculty and admin dashboards
4. ✅ Review analytics and reports
5. ✅ Configure security settings
6. ✅ Customize for your institution

---

## 📞 Support

For issues or questions:
- Check [README.md](README.md) for API documentation
- Review [QUICK_START.md](QUICK_START.md) for quick reference
- Run test scripts to identify issues
- Check application logs in `/tmp/attendance.log`

---

## 📄 License

This project is for educational purposes. Modify and use as needed for your institution.

---

**Last Updated**: January 17, 2026
**Version**: 1.0.0
