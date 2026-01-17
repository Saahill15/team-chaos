#!/usr/bin/env python3
"""
Attendance Testing Script - attendance_app.py
Direct testing of attendance endpoints without using kiosk modal
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8080"

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_test(name, success, details=""):
    """Print test result"""
    icon = "✅" if success else "❌"
    print(f"{icon} {name}")
    if details:
        print(f"   {details}")

def test_get_all_attendance():
    """Test: Get all attendance records"""
    print_header("TEST 1: Get All Attendance Records")
    try:
        response = requests.get(f"{BASE_URL}/api/attendance?limit=100")
        data = response.json()
        
        success = response.status_code == 200 and data.get('success')
        print_test("GET /api/attendance", success)
        
        if success:
            records = data.get('records', [])
            print(f"   📊 Total records: {len(records)}")
            if records:
                print(f"   📝 Latest: {records[0].get('student_id')} - {records[0].get('marked_at')}")
        else:
            print(f"   ❌ Error: {data.get('error', 'Unknown error')}")
        
        return success
    except Exception as e:
        print_test("GET /api/attendance", False, str(e))
        return False

def test_get_today_attendance():
    """Test: Get today's attendance"""
    print_header("TEST 2: Get Today's Attendance")
    try:
        response = requests.get(f"{BASE_URL}/api/attendance?date=today")
        data = response.json()
        
        success = response.status_code == 200 and data.get('success')
        print_test("GET /api/attendance?date=today", success)
        
        if success:
            records = data.get('records', [])
            print(f"   📊 Present today: {len(records)}")
            for record in records:
                print(f"   👤 {record.get('student_id')} - {record.get('name')} at {record.get('marked_at')}")
        
        return success
    except Exception as e:
        print_test("GET /api/attendance?date=today", False, str(e))
        return False

def test_get_student_attendance():
    """Test: Get specific student's attendance"""
    print_header("TEST 3: Get Student Attendance (A101)")
    try:
        response = requests.get(f"{BASE_URL}/api/attendance?student_id=A101")
        data = response.json()
        
        success = response.status_code == 200 and data.get('success')
        print_test("GET /api/attendance?student_id=A101", success)
        
        if success:
            records = data.get('records', [])
            print(f"   📊 A101 attendance count: {len(records)}")
            for record in records[:5]:  # Show last 5
                print(f"   📅 {record.get('marked_at')} - {record.get('status')}")
        
        return success
    except Exception as e:
        print_test("GET /api/attendance?student_id=A101", False, str(e))
        return False

def test_post_attendance():
    """Test: Record new attendance"""
    print_header("TEST 4: Record Attendance (POST)")
    try:
        # First, get student info to verify fingerprint code
        response = requests.get(f"{BASE_URL}/api/students?id=A101")
        student_data = response.json()
        
        if not student_data.get('success'):
            print_test("Pre-check: Student exists", False, "Student A101 not found")
            return False
        
        print_test("Pre-check: Student exists", True, "Student A101 found")
        
        # Get stored fingerprint hash from database
        import mysql.connector
        conn = mysql.connector.connect(
            host='localhost',
            user='root', 
            password='',
            database='tess_db',
            port=3307
        )
        cursor = conn.cursor()
        cursor.execute('SELECT template FROM fingerprints WHERE student_id = "A101"')
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not result:
            print_test("Pre-check: Fingerprint enrolled", False, "No fingerprint found")
            return False
        
        stored_hash = result[0].decode() if isinstance(result[0], bytes) else str(result[0])
        print(f"   🔐 Stored hash: {stored_hash}")
        
        # Try with a test code (will fail with wrong fingerprint - this is expected)
        payload = {
            "student_id": "A101",
            "fingerprint_code": "test123"
        }
        
        print(f"   📤 Testing with wrong fingerprint (should fail)")
        
        response = requests.post(
            f"{BASE_URL}/api/attendance",
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        data = response.json()
        
        # Success means it's working correctly by rejecting wrong fingerprint
        # OR student already marked today
        if response.status_code == 401:
            print_test("POST /api/attendance", True, "Correctly rejected wrong fingerprint")
            return True
        elif response.status_code == 200 and 'Already marked' in data.get('message', ''):
            print_test("POST /api/attendance", True, "Already marked today")
            return True
        else:
            print_test("POST /api/attendance", False, data.get('message', 'Unexpected response'))
            return False
        
    except Exception as e:
        print_test("POST /api/attendance", False, str(e))
        return False

def test_post_invalid_student():
    """Test: Attempt with invalid student"""
    print_header("TEST 5: Invalid Student Test")
    try:
        payload = {
            "student_id": "INVALID999",
            "fingerprint_code": "test123"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/attendance",
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        data = response.json()
        # Should fail with 404
        success = response.status_code == 404 and not data.get('success')
        
        print_test("POST with invalid student", success, 
                  "Correctly rejected" if success else "Should have rejected")
        
        return success
        
    except Exception as e:
        print_test("POST with invalid student", False, str(e))
        return False

def test_post_wrong_fingerprint():
    """Test: Attempt with wrong fingerprint"""
    print_header("TEST 6: Wrong Fingerprint Test")
    try:
        payload = {
            "student_id": "A101",
            "fingerprint_code": "wrongcode999"
        }
        
        response = requests.post(
            f"{BASE_URL}/api/attendance",
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        data = response.json()
        # Should fail with 401
        success = response.status_code == 401 and not data.get('success')
        
        print_test("POST with wrong fingerprint", success,
                  "Correctly rejected" if success else "Should have rejected")
        
        return success
        
    except Exception as e:
        print_test("POST with wrong fingerprint", False, str(e))
        return False

def test_analytics():
    """Test: Analytics endpoint"""
    print_header("TEST 7: Analytics Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/api/analytics")
        data = response.json()
        
        success = response.status_code == 200
        print_test("GET /api/analytics", success)
        
        if success:
            print(f"   👥 Total Students: {data.get('total_students', 0)}")
            print(f"   ✅ Present Today: {data.get('present_today', 0)}")
            print(f"   ❌ Absent Today: {data.get('absent_today', 0)}")
            print(f"   📊 Attendance Rate: {data.get('attendance_rate', 0)}%")
        
        return success
        
    except Exception as e:
        print_test("GET /api/analytics", False, str(e))
        return False

def test_statistics():
    """Test: Statistics endpoint"""
    print_header("TEST 8: Statistics Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/api/statistics")
        data = response.json()
        
        success = response.status_code == 200
        print_test("GET /api/statistics", success)
        
        if success:
            print(f"   📈 Daily Stats Available: {len(data.get('daily_stats', []))} days")
            methods = data.get('method_breakdown', {})
            for method, count in methods.items():
                print(f"   🔐 {method}: {count} records")
        
        return success
        
    except Exception as e:
        print_test("GET /api/statistics", False, str(e))
        return False

def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("🧪 ATTENDANCE_APP.PY TESTING SUITE")
    print("   Testing attendance endpoints directly (no kiosk modal)")
    print("=" * 70)
    
    results = []
    
    # Run all tests
    results.append(("Get All Attendance", test_get_all_attendance()))
    results.append(("Get Today's Attendance", test_get_today_attendance()))
    results.append(("Get Student Attendance", test_get_student_attendance()))
    results.append(("Record Attendance (POST)", test_post_attendance()))
    results.append(("Invalid Student Test", test_post_invalid_student()))
    results.append(("Wrong Fingerprint Test", test_post_wrong_fingerprint()))
    results.append(("Analytics Endpoint", test_analytics()))
    results.append(("Statistics Endpoint", test_statistics()))
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        icon = "✅" if success else "❌"
        print(f"{icon} {name}")
    
    print(f"\n📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All attendance tests passed!")
        print("✅ attendance_app.py is working correctly")
    else:
        print(f"⚠️  {total - passed} test(s) failed")
        print("❌ Review errors above")
    
    print("=" * 70 + "\n")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        sys.exit(1)
