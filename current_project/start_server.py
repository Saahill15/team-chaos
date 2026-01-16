"""
TESS Server Launcher
Simplified server startup script
"""
import subprocess
import sys
import os

# Change to the script's directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("\n" + "="*60)
print("  TESS Portal Server")
print("="*60 + "\n")
print("Starting Flask server...")
print("\nPortal URLs:")
print("  http://localhost:5000/mfa-login.html")
print("  http://localhost:5000/student-portal.html")
print("  http://localhost:5000/faculty-portal.html")
print("  http://localhost:5000/admin-dashboard.html")
print("\nPress Ctrl+C to stop the server\n")
print("="*60 + "\n")

# Run the main app
python_exe = r"C:\Users\Jaymit\AppData\Local\Programs\Python\Python312\python.exe"
subprocess.run([python_exe, "app.py"])
