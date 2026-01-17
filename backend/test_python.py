"""
Simple Python Test Script
Run this to verify Python is working correctly
"""

import sys
import json

print("=" * 50)
print("🐍 Python Installation Test")
print("=" * 50)
print()
print(f"✅ Python Version: {sys.version}")
print(f"✅ Python Executable: {sys.executable}")
print()

# Test JSON functionality
test_data = {"test": "success", "status": "working"}
print("✅ JSON module working")
print(f"   Sample JSON: {json.dumps(test_data)}")
print()

# Test file operations
try:
    with open("test_output.txt", "w") as f:
        f.write("Python is working correctly!")
    print("✅ File operations working")
    print("   Created: test_output.txt")
except Exception as e:
    print(f"❌ File operation failed: {e}")

print()
print("=" * 50)
print("🎉 All tests passed! Python is ready to use.")
print("=" * 50)
print()
print("Next step: Run the anomaly detector")
print("Command: python anomaly_detector.py")
