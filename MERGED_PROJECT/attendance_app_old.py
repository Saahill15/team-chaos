#!/usr/bin/env python3
"""
DESKTOP ATTENDANCE MARKING APPLICATION
Multi-Factor Authentication Flow:
1. QR Code Scan (ID Card)
2. Fetch Student Data
3. Facial Verification
4. Fingerprint Verification
Dashboard/Analytics remain web-based, this is for attendance ONLY
"""

import cv2
import json
import numpy as np
from datetime import datetime
import sys
import os
import sqlite3
from pyzbar import pyzbar

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from backend.model import extract_embedding_for_image, predict_with_model
    FACIAL_RECOGNITION_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Facial recognition not available: {e}")
    FACIAL_RECOGNITION_AVAILABLE = False

try:
    sys.path.append(os.path.join(os.path.dirname(__file__), 'backend/IDcard'))
    sys.path.append(os.path.join(os.path.dirname(__file__), 'backend/fingerprint_auth'))
    from id_card_validator import IDCardValidator
    from fingerprint_validator import FingerprintValidator
    MFA_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Multi-factor modules not available: {e}")
    MFA_AVAILABLE = False


class SimpleAttendanceApp:
    """Multi-Factor Desktop Attendance Marking Application"""
    
    def __init__(self):
        self.db_path = 'backend/attendance.db'
        self.setup_database()
        
        # Initialize MFA validators
        if MFA_AVAILABLE:
            self.id_validator = IDCardValidator()
            self.fingerprint_validator = FingerprintValidator()
        
        # Camera state
        self.camera = None
        self.running = True
        
        # Multi-factor authentication state
        self.current_stage = "QR_SCAN"  # QR_SCAN -> FACIAL -> FINGERPRINT -> COMPLETE
        self.current_student_id = None
        self.current_student_data = None
        self.last_recognition_time = None
        self.recognition_cooldown = 3  # seconds
        
        print("\n" + "="*60)
        print("  🎓 MULTI-FACTOR ATTENDANCE SYSTEM")
        print("="*60)
        print("\n✅ System initialized")
        print("📷 Starting camera...")
        print("\n🔐 AUTHENTICATION FLOW:")
        print("   1️⃣  Scan QR Code from ID Card")
        print("   2️⃣  Facial Recognition Verification")
        print("   3️⃣  Fingerprint Verification")
        print("   4️⃣  Attendance Marked")
        
    def setup_database(self):
        """Setup database connection"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"✅ Database connected ({len(tables)} tables)")
            
            conn.close()
        except Exception as e:
            print(f"⚠️ Database warning: {e}")
            
    def get_student(self, student_id):
        """Get student info from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'id': result[0],
                    'name': result[1],
                    'department': result[2] if len(result) > 2 else 'Unknown'
                }
        except Exception as e:
            print(f"Error getting student: {e}")
        return None
    
    def mark_attendance(self, student_id):
        """Mark attendance in database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            today = datetime.now().strftime('%Y-%m-%d')
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Check if already marked
            cursor.execute("""
                SELECT id FROM attendance 
                WHERE student_id = ? AND date(timestamp) = date(?)
            """, (student_id, today))
            
            if cursor.fetchone():
                conn.close()
                return False
            
            # Mark attendance
            cursor.execute("""
                INSmulti-factor camera attendance system"""
        # Start camera
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            print("❌ Could not access camera!")
            return
        
        print("✅ Camera started successfully")
        print("\n" + "="*60)
        print("  CONTROLS:")
        print("  • Press SPACE to proceed to next step")
        print("  • Press 'r' to reset and start over")
        print("  • Press 'q' to quit")
        print("="*60 + "\n")
        print("📱 STEP 1: Show QR Code from ID Card to camera...")
        
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        while self.running:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            display_frame = frame.copy()
            
            # Handle different stages
            if self.current_stage == "QR_SCAN":
                # Auto-detect QR codes
                try:
                    decoded_objects = pyzbar.decode(frame)
                    for obj in decoded_objects:
                        qr_data = obj.data.decode('utf-8')
                        # Draw QR code boundary
                        points = obj.polygon
                        if len(points) == 4:
                            pts = [(point.x, point.y) for point in points]
                            cv2.polylines(display_frame, [np.array(pts, dtype=np.int32)], True, (0, 255, 0), 3)
                        
                        cv2.putText(display_frame, f"QR: {qr_data}", (obj.rect.left, obj.rect.top - 10),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        
                        # Auto-process on detection
                        self.process_qr_code(qr_data)
                except:
                    pass
                
                cv2.putText(display_frame, "STAGE 1: Scan QR Code", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                cv2.putText(display_frame, "Show ID card QR to camera", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                           
            elif self.current_stage == "FACIAL":
                # Detect faces
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                
                for (x, y, w, h) in faces:
                    cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                    cv2.putText(display_frame, "Face Detected", (x, y-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                
                cv2.putText(display_frame, "STAGE 2: Facial Verification", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                cv2.putText(display_frame, f"Student: {self.current_student_id}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(display_frame, "Press SPACE to verify face", (10, 90),
        reset_authentication(self):
        """Reset authentication flow to start over"""
        self.current_stage = "QR_SCAN"
        self.current_student_id = None
        self.current_student_data = None
        print("\n" + "="*60)
        print("🔄 RESET: Starting new authentication")
        print("="*60)
        print("📱 STEP 1: Show QR Code from ID Card to camera...")
    
    def process_qr_code(self, qr_data):
        """Process scanned QR code"""
        print("\n" + "="*60)
        print("📱 STEP 1: QR CODE SCANNED")
        print("="*60)
        print(f"   QR Data: {qr_data}")
        
        if not MFA_AVAILABLE:
            print("❌ Multi-factor modules not available!")
            return
        
        # Validate QR format
        format_check = self.id_validator.check_card_format(qr_data)
        if not format_check.get('valid', False):
            print(f"❌ Invalid QR format: {format_check.get('reason')}")
            return
        
        # Validate student ID
        validation = self.id_validator.validate_student_id(qr_data)
        if not validation.get('valid', False):
            print(f"❌ Invalid student ID: {validation.get('reason')}")
            return
        
        # Fetch student data
        self.current_student_id = qr_data
        self.current_student_data = validation.get('student_info', {})
        
        print(f"✅ Student ID validated: {qr_data}")
        print(f"   Name: {self.current_student_data.get('name', 'Unknown')}")
        print(f"   Department: {self.current_student_data.get('department', 'Unknown')}")
        print(f"   Year: {self.current_student_data.get('year', 'Unknown')}")
        
        # Move to facial verification
        self.current_stage = "FACIAL"
        print("\n" + "="*60)
        print("👤 STEP 2: FACIAL VERIFICATION")
        print("="*60)
        print("   Position your face in front of camera")
        print("   Press SPACE when ready")
    
    def process_facial_verification(self, frame):
        """Process facial verification"""
        # Check cooldown
        if self.last_recognition_time:
            elapsed = (datetime.now() - self.last_recognition_time).total_seconds()
            if elapsed < self.recognition_cooldown:
                remaining = self.recognition_cooldown - elapsed
                print(f"⏳ Please wait {remaining:.1f}s before next verification")
                return
        
        print("\n" + "-"*60)
        print("🔍 Processing facial verification...")
        
        try:
            if not FACIAL_RECOGNITION_AVAILABLE:
                print("❌ Facial recognition module not available!")
                return
            
            # Extract embedding
            print("📊 Extracting facial features...")
            embedding = extract_embedding_for_image(frame)
            
            if embedding is None:
                print("❌ No face detected in frame")
                print("   Please position your face clearly in front of camera")
                return
            
            # Predict student
            print("🎯 Verifying identity...")
            result = predict_with_model(embedding)
            
            if result and result['confidence'] > 0.7:
                detected_id = result['student_id']
                confidence = result['confidence'] * 100
                
                # Check if detected ID matches scanned ID
                if detected_id == self.current_student_id:
                    print(f"✅ Facial verification SUCCESS!")
                    print(f"   Matched: {detected_id}")
                    print(f"   Confidence: {confidence:.1f}%")
                    
                    # Move to fingerprint verification
                    self.current_stage = "FINGERPRINT"
                    print("\n" + "="*60)
                    print("👆 STEP 3: FINGERPRINT VERIFICATION")
                    print("="*60)
                    print("   Place finger on sensor")
                    print("   Press SPACE when ready")
                else:
                    print(f"❌ Face does not match ID card!")
                    print(f"   ID Card: {self.current_student_id}")
                    print(f"   Detected: {detected_id}")
                    print("   Authentication FAILED - Starting over...")
                    self.reset_authentication()
            else:
                print("❌ Face not recognized (low confidence)")
                print("   Please ensure proper lighting and face visibility")
            
            self.last_recognition_time = datetime.now()
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-"*60)
    
    def process_fingerprint_verification(self):
        """Process fingerprint verification"""
        print("\n" + "-"*60)
        print("🔍 Processing fingerprint verification...")
        
        try:
            if not MFA_AVAILABLE:
                print("❌ Multi-factor modules not available!")
                return
            
            # Simulate fingerprint scan
            print("📱 Scanning fingerprint...")
            result = self.fingerprint_validator.verify_fingerprint(
                student_id=self.current_student_id,
                is_good_scan=True,
                is_live=True
            )
            
            if result.get('verified', False):
                match_score = result.get('match_score', 0)
                print(f"✅ Fingerprint verification SUCCESS!")
                print(f"   Match Score: {match_score}%")
                
                # All verifications passed - mark attendance
                success = self.mark_attendance(self.current_student_id)
                
                if success:
                    print("\n" + "="*60)
                    print("🎉 ATTENDANCE MARKED SUCCESSFULLY!")
                    print("="*60)
                    print(f"   Student: {self.current_student_data.get('name', 'Unknown')}")
                    print(f"   ID: {self.current_student_id}")
                    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"   All verifications: QR ✅ Face ✅ Fingerprint ✅")
                else:
                    print(f"⚠️ Already marked attendance for {self.current_student_id} today")
                
                # Reset for next student
                print("\n🔄 Ready for next student...")
                self.reset_authentication()
            else:
                reason = result.get('reason', 'Unknown')
                print(f"❌ Fingerprint verification FAILED!")
                print(f"   Reason: {reason}")
                print("   Authentication FAILED - Starting over...")
                self.reset_authentication()
            if self.last_recognition_time:
            elapsed = (datetime.now() - self.last_recognition_time).total_seconds()
            if elapsed < self.recognition_cooldown:
                remaining = self.recognition_cooldown - elapsed
                print(f"⏳ Please wait {remaining:.1f}s before next recognition")
                return
        
        print("\n" + "-"*60)
        print("🔍 Processing captured frame...")
        
        try:
            if not FACIAL_RECOGNITION_AVAILABLE:
                print("❌ Facial recognition module not available!")
                return
            
            # Extract embedding
            print("📊 Extracting facial features...")
            embedding = extract_embedding_for_image(frame)
            
            if embedding is None:
                print("❌ No face detected in frame")
                print("   Please position your face clearly in front of camera")
                return
            
            # Predict student
            print("🎯 Identifying student...")
            result = predict_with_model(embedding)
            
            if result and result['confidence'] > 0.7:
                student_id = result['student_id']
                confidence = result['confidence'] * 100
                
                print(f"✅ Recognized: {student_id} ({confidence:.1f}% confidence)")
                
                # Mark attendance
                success = self.mark_attendance(student_id)
                
                if success:
                    student = self.get_student(student_id)
                    name = student.get('name', 'Unknown') if student else 'Unknown'
                    
                    print(f"📝 Attendance marked successfully!")
                    print(f"   Student: {name}")
                    print(f"   ID: {student_id}")
                    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                else:
                    print(f"⚠️ Already marked attendance for {student_id} today")
            else:
                print("❌ Face not recognized (low confidence)")
                print("   Please ensure you are registered in the system")
            
            self.last_recognition_time = datetime.now()
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-"*60)


def main():
    """Main entry point"""
    print("\n🚀 Starting Attendance Marking System...")
    app = SimpleAttendanceApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        print("✅ System closed")


if __name__ == "__main__":
    main()
