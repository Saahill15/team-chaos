#!/bin/bash
# Comprehensive debugging script for Facial Recognition System

echo "=================================="
echo "🔍 SYSTEM DEBUG REPORT"
echo "=================================="
echo ""

# 1. Check if server is running
echo "1️⃣ Flask Server Status:"
if lsof -i:5001 > /dev/null 2>&1; then
    echo "   ✅ Server is running on port 5001"
else
    echo "   ❌ Server is NOT running"
    echo "   Starting server..."
    cd /Users/Sahil/Downloads/Digital-Facial-Recognisation-Attendance-System-main
    nohup .venv/bin/python app.py > /tmp/flask.log 2>&1 &
    sleep 3
fi
echo ""

# 2. Check model file
echo "2️⃣ Model Status:"
if [ -f model.pkl ]; then
    echo "   ✅ Model exists ($(ls -lh model.pkl | awk '{print $5}'))"
else
    echo "   ❌ Model NOT found - needs training"
    echo "   → Visit: http://127.0.0.1:5001/train_model"
fi
echo ""

# 3. Check database
echo "3️⃣ Database Status:"
STUDENT_COUNT=$(sqlite3 attendance.db "SELECT COUNT(*) FROM students;")
ATTENDANCE_COUNT=$(sqlite3 attendance.db "SELECT COUNT(*) FROM attendance;")
echo "   📊 Students registered: $STUDENT_COUNT"
echo "   📊 Attendance records: $ATTENDANCE_COUNT"
sqlite3 attendance.db "SELECT '   👤 ' || name || ' (ID: ' || id || ')' FROM students;"
echo ""

# 4. Check dataset
echo "4️⃣ Dataset Status:"
for dir in dataset/*/; do
    if [ -d "$dir" ]; then
        ID=$(basename "$dir")
        COUNT=$(ls -1 "$dir" 2>/dev/null | wc -l | tr -d ' ')
        NAME=$(sqlite3 attendance.db "SELECT name FROM students WHERE id=$ID;" 2>/dev/null)
        echo "   📁 Student $ID ($NAME): $COUNT images"
    fi
done
echo ""

# 5. Test endpoints
echo "5️⃣ Testing Endpoints:"
curl -s -o /dev/null -w "   / (Homepage): %{http_code}\n" http://127.0.0.1:5001/
curl -s -o /dev/null -w "   /analytics_page: %{http_code}\n" http://127.0.0.1:5001/analytics_page
curl -s -o /dev/null -w "   /mark_attendance: %{http_code}\n" http://127.0.0.1:5001/mark_attendance
curl -s -o /dev/null -w "   /train_model: %{http_code}\n" http://127.0.0.1:5001/train_model
echo ""

# 6. Check liveness detection
echo "6️⃣ Liveness Detection Features:"
if grep -q "REQUIRED_FRAMES" static/js/camera_mark.js; then
    FRAMES=$(grep "REQUIRED_FRAMES" static/js/camera_mark.js | grep -o '[0-9]*')
    echo "   ✅ Multi-frame verification: $FRAMES frames"
fi
if grep -q "detectMotion" static/js/camera_mark.js; then
    echo "   ✅ Motion detection: Enabled"
fi
if grep -q "inconsistent_multi_frame" app.py; then
    echo "   ✅ Cross-frame validation: Enabled"
fi
echo ""

# 7. Check security features
echo "7️⃣ Security Features:"
if grep -q "duplicate_attendance" app.py; then
    echo "   ✅ Duplicate attendance blocking"
fi
if grep -q "is_suspicious_activity" app.py; then
    echo "   ✅ Anomaly detection"
fi
if grep -q "log_failed_attempt" app.py; then
    echo "   ✅ Failed attempt tracking"
fi
echo ""

# 8. Check for errors in log
echo "8️⃣ Recent Server Logs:"
if [ -f /tmp/flask.log ]; then
    tail -10 /tmp/flask.log | sed 's/^/   /'
elif [ -f /tmp/flask_debug.log ]; then
    tail -10 /tmp/flask_debug.log | sed 's/^/   /'
else
    echo "   No log file found"
fi
echo ""

echo "=================================="
echo "✅ Debug report complete!"
echo "=================================="
echo ""
echo "🚀 Quick Actions:"
echo "   • Dashboard: http://127.0.0.1:5001"
echo "   • Train Model: http://127.0.0.1:5001/train_model"
echo "   • Mark Attendance: http://127.0.0.1:5001/mark_attendance"
echo "   • Analytics: http://127.0.0.1:5001/analytics_page"
echo ""
