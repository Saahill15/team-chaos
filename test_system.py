#!/usr/bin/env python3
"""
Test Script - Multi-Factor Attendance System
Tests all major endpoints and features
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8080"

def test_endpoint(name, method, url, data=None):
    """Test an API endpoint"""
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{url}")
        else:
            response = requests.post(f"{BASE_URL}{url}", json=data)
        
        status = "✅" if response.status_code == 200 else "❌"
        print(f"{status} {name}: {response.status_code}")
        if response.status_code != 200:
            print(f"   Error: {response.text[:100]}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ {name}: {str(e)}")
        return False

def main():
    print("=" * 60)
    print("🧪 Testing Multi-Factor Attendance System")
    print("=" * 60)
    print()
    
    results = []
    
    # Test 1: Students API
    print("📋 Testing Student Management...")
    results.append(test_endpoint("Get Students", "GET", "/api/students"))
    results.append(test_endpoint("Get Student by ID", "GET", "/api/students?id=A101"))
    print()
    
    # Test 2: Analytics
    print("📊 Testing Analytics...")
    results.append(test_endpoint("Get Analytics", "GET", "/api/analytics"))
    results.append(test_endpoint("Get Statistics", "GET", "/api/statistics"))
    print()
    
    # Test 3: Attendance
    print("📝 Testing Attendance...")
    results.append(test_endpoint("Get Attendance", "GET", "/api/attendance?limit=10"))
    results.append(test_endpoint("Get Today's Attendance", "GET", "/api/attendance?date=today"))
    print()
    
    # Test 4: UI Pages
    print("🌐 Testing UI Pages...")
    results.append(test_endpoint("Kiosk UI", "GET", "/kiosk"))
    results.append(test_endpoint("Faculty Portal", "GET", "/frontend/faculty-portal.html"))
    results.append(test_endpoint("Student Registration", "GET", "/frontend/student-registration.html"))
    print()
    
    # Summary
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready for GitHub submission.")
    else:
        print(f"⚠️  {total - passed} tests failed. Please review errors above.")
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
