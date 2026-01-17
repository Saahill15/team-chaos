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
import time
import sys
import os
import mysql.connector
from mysql.connector import Error

# QR Code support (optional, will work without it too)
try:
    from pyzbar import pyzbar
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False
    print("Note: Install 'pyzbar' for automatic QR detection")

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from backend.model import extract_embedding_for_image, predict_with_model, load_model_if_exists
    FACIAL_RECOGNITION_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Facial recognition not available: {e}")
    FACIAL_RECOGNITION_AVAILABLE = False
    load_model_if_exists = None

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
        # MySQL Configuration
        self.mysql_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'tess_db',
            'port': 3307,
            'autocommit': True
        }
        self.setup_database()
        
        # Initialize MFA validators
        if MFA_AVAILABLE:
            self.id_validator = IDCardValidator()
            self.fingerprint_validator = FingerprintValidator()
        
        # Load facial recognition model
        self.model = None
        if FACIAL_RECOGNITION_AVAILABLE and load_model_if_exists:
            print("🤖 Loading facial recognition model...")
            self.model = load_model_if_exists()
            if self.model:
                print("✅ Model loaded successfully")
            else:
                print("⚠️ No trained model found, attempting auto-training...")
                # Try to auto-train the model
                try:
                    from backend.model import auto_train_if_needed
                    if auto_train_if_needed():
                        # Try loading again after training
                        self.model = load_model_if_exists()
                        if self.model:
                            print("✅ Model trained and loaded successfully!")
                except Exception as e:
                    print(f"⚠️ Auto-training failed: {e}")
        
        # Camera state
        self.camera = None
        self.running = True
        
        # Multi-factor authentication state
        self.current_stage = "QR_SCAN"  # QR_SCAN -> FACIAL -> FINGERPRINT -> SUCCESS -> COMPLETE
        self.current_student_id = None
        self.fingerprint_input = ""  # Store fingerprint code input
        self.current_student_data = None
        self.success_display_time = None  # Time when success screen was shown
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
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor()
            
            # Check if tables exist
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"✅ Database connected ({len(tables)} tables)")
            
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"⚠️ Database warning: {e}")
            
    def get_student(self, student_id):
        """Get student info from database"""
        try:
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT student_id, name, department FROM students WHERE student_id = %s", (student_id,))
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result:
                return {
                    'id': result['student_id'],
                    'name': result['name'],
                    'department': result.get('department', 'Unknown')
                }
        except Exception as e:
            print(f"Error getting student: {e}")
        return None
    
    def mark_attendance(self, student_id):
        """Mark attendance in database"""
        try:
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor()
            
            today = datetime.now().strftime('%Y-%m-%d')
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Check if already marked
            cursor.execute("""
                SELECT id FROM attendance 
                WHERE student_id = %s AND DATE(marked_at) = %s
            """, (student_id, today))
            
            if cursor.fetchone():
                cursor.close()
                conn.close()
                return False
            
            # Mark attendance
            cursor.execute("""
                INSERT INTO attendance (student_id, marked_at, status, method)
                VALUES (%s, %s, 'present', 'multi-factor')
            """, (student_id, now))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error marking attendance: {e}")
            return False
    
    def reset_authentication(self):
        """Reset authentication flow to start over"""
        self.current_stage = "QR_SCAN"
        self.current_student_id = None
        self.current_student_data = None
        self.fingerprint_input = ""
        self.success_display_time = None
        print("\n" + "="*60)
        print("🔄 RESET: Starting new authentication")
        print("="*60)
        print("📱 STEP 1: Show QR Code from ID Card to camera...")
    
    def process_qr_code(self, qr_data):
        """Process scanned QR code - Simple direct database lookup"""
        print("\n" + "="*60)
        print("📱 STEP 1: QR CODE SCANNED")
        print("="*60)
        print(f"   QR Data: {qr_data}")
        
        # Extract student_id from JSON QR code
        student_id = None
        try:
            qr_json = json.loads(qr_data)
            if 'student_id' in qr_json:
                student_id = qr_json['student_id']
                print(f"   ✓ Extracted student_id: {student_id}")
            else:
                print(f"❌ No student_id in QR data")
                return
        except json.JSONDecodeError:
            print(f"❌ Invalid QR format - not JSON")
            return
        
        # Direct database lookup
        student_data = self.get_student(student_id)
        if not student_data:
            print(f"❌ Student {student_id} not found in database")
            return
        
        # Store student data
        self.current_student_id = student_id
        self.current_student_data = student_data
        
        print(f"✅ Student verified: {student_data.get('name', 'Unknown')}")
        print(f"   Department: {student_data.get('department', 'Unknown')}")
        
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
            
            # Check if model is loaded
            if self.model is None:
                print("❌ Facial recognition model not loaded")
                print("   Please train the model first or skip this step")
                return
            
            # Predict student
            print("🎯 Verifying identity...")
            label, confidence = predict_with_model(self.model, embedding)
            
            detected_id = str(label)
            confidence_pct = confidence * 100
            
            print(f"   Detected: {detected_id} (Confidence: {confidence_pct:.1f}%)")
            
            # Optimized threshold - lowered to 0.20 (20%) for better recognition
            if confidence > 0.20:
                # Check if detected ID matches scanned ID
                if detected_id == self.current_student_id:
                    print(f"✅ Facial verification SUCCESS!")
                    print(f"   Matched: {detected_id}")
                    print(f"   Confidence: {confidence_pct:.1f}%")
                    
                    # Move to fingerprint verification (keep camera open)
                    self.current_stage = "FINGERPRINT"
                    print("\n" + "="*60)
                    print("🔐 STEP 3: FINGERPRINT CODE VERIFICATION")
                    print("="*60)
                    print("   Type your 4-6 character fingerprint code on screen")
                    return  # Exit the facial verification function
                else:
                    print(f"❌ Face does not match ID card!")
                    print(f"   ID Card: {self.current_student_id}")
                    print(f"   Detected: {detected_id}")
                    if confidence > 0.6:
                        print("   High confidence mismatch - Starting over...")
                        self.reset_authentication()
                    else:
                        print("   Low confidence - Try again with better lighting")
            else:
                print("❌ Face not recognized (low confidence)")
                print(f"   Confidence: {confidence_pct:.1f}%")
                print("   Tips: Ensure good lighting, face camera directly, remove glasses")
            
            self.last_recognition_time = datetime.now()
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-"*60)
    
    def process_fingerprint_verification(self):
        """Process fingerprint code verification (hashed) using on-screen input"""
        
        try:
            # Get fingerprint code from on-screen input
            fp_input = self.fingerprint_input.strip().upper()
            
            if not fp_input:
                print("❌ No fingerprint code entered")
                return
            
            print(f"\n" + "-"*60)
            print(f"🔐 Verifying fingerprint code: {fp_input}")
            
            # Simple hash function (same as frontend)
            def simple_hash(s):
                hash_val = 0
                for char in s:
                    hash_val = ((hash_val << 5) - hash_val) + ord(char)
                    hash_val = hash_val & 0xffffffff
                return 'FP_' + format(abs(hash_val), 'x')
            
            # Hash the input
            hashed_input = simple_hash(fp_input)
            
            # Get stored fingerprint from database
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT template FROM fingerprints WHERE student_id = %s",
                (self.current_student_id,)
            )
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result:
                stored_hash = result['template'].decode() if isinstance(result['template'], bytes) else str(result['template'])
                
                if hashed_input == stored_hash:
                    print(f"✅ Fingerprint code verification SUCCESS!")
                    
                    # Mark attendance
                    success = self.mark_attendance(self.current_student_id)
                    
                    print("\n" + "="*60)
                    print("🎉 ATTENDANCE MARKED SUCCESSFULLY!")
                    print("="*60)
                    print(f"   Student: {self.current_student_data.get('name', 'Unknown')}")
                    print(f"   ID: {self.current_student_id}")
                    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"   All verifications: QR ✅ Face ✅ Fingerprint Code ✅")
                    
                    if not success:
                        print(f"   ⚠️ Note: Already marked today")
                    
                    # Move to success stage (show on screen)
                    self.current_stage = "SUCCESS"
                    self.success_display_time = datetime.now()
                    return
                else:
                    print(f"❌ Fingerprint code does not match!")
                    print("   Authentication FAILED - Starting over...")
                    self.reset_authentication()
            else:
                print(f"❌ No fingerprint code found for student {self.current_student_id}")
                print("   Student must enroll fingerprint code during registration")
                print("   Press ENTER to continue...")
                input()
                self.reset_authentication()
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            self.reset_authentication()
        
        print("-"*60)
        
    def run(self):
        """Run the multi-factor camera attendance system"""
        # Start camera with optimized settings
        self.camera = cv2.VideoCapture(0)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, 30)
        if not self.camera.isOpened():
            print("❌ Could not access camera!")
            return
        
        print("✅ Camera started successfully")
        print("\n" + "="*60)
        print("  CONTROLS:")
        print("  • AUTOMATIC QR scanning - show ID card to camera")
        print("  • Press SPACE to proceed to next step")
        print("  • Press 'r' to reset and start over")
        print("  • Press 'q' to quit")
        print("="*60 + "\n")
        print("📱 STEP 1: Show QR Code from ID Card to camera...")
        
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        qr_detector = cv2.QRCodeDetector()
        input_text = ""
        
        while self.running:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            display_frame = frame.copy()
            
            # Handle different stages
            if self.current_stage == "QR_SCAN":
                # Try automatic QR detection
                qr_found = False
                
                if QR_AVAILABLE:
                    try:
                        decoded_objects = pyzbar.decode(frame)
                        for obj in decoded_objects:
                            qr_data = obj.data.decode('utf-8')
                            # Draw rectangle around QR code
                            points = obj.polygon
                            if len(points) == 4:
                                pts = [(point.x, point.y) for point in points]
                                cv2.polylines(display_frame, [np.array(pts, dtype=np.int32)], True, (0, 255, 0), 3)
                            self.process_qr_code(qr_data)
                            qr_found = True
                            break
                    except:
                        pass
                
                if not qr_found:
                    # Fallback: OpenCV QR detector
                    try:
                        data, bbox, _ = qr_detector.detectAndDecode(frame)
                        if data:
                            if bbox is not None:
                                bbox = bbox.astype(int)
                                cv2.polylines(display_frame, [bbox], True, (0, 255, 0), 3)
                            self.process_qr_code(data)
                            qr_found = True
                    except:
                        pass
                
                # Display instructions
                cv2.putText(display_frame, "STEP 1: Show QR Code to Camera", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                cv2.putText(display_frame, "Or type ID: " + input_text + "_", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(display_frame, "(Type ID and press ENTER)", (10, 110),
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
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                           
            elif self.current_stage == "FINGERPRINT":
                # Get student name for display
                student_data = self.get_student(self.current_student_id)
                student_name = student_data.get('name', 'Unknown') if student_data else 'Unknown'
                
                cv2.putText(display_frame, "STEP 3: Type Fingerprint Code", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                cv2.putText(display_frame, f"Student: {student_name}", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(display_frame, f"ID: {self.current_student_id}", (10, 100),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)
                cv2.putText(display_frame, "Code: " + self.fingerprint_input + "_", (10, 140),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(display_frame, "(Type code and press ENTER)", (10, 180),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                           
            elif self.current_stage == "SUCCESS":
                # Green overlay for success
                overlay = display_frame.copy()
                cv2.rectangle(overlay, (0, 0), (display_frame.shape[1], display_frame.shape[0]), (0, 255, 0), -1)
                cv2.addWeighted(overlay, 0.3, display_frame, 0.7, 0, display_frame)
                
                # Get student name
                student_data = self.get_student(self.current_student_id)
                student_name = student_data.get('name', 'Unknown') if student_data else 'Unknown'
                
                # Large success message
                cv2.putText(display_frame, "ATTENDANCE MARKED!", (60, 180),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                cv2.putText(display_frame, "SUCCESS!", (180, 240),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
                
                # Student details
                cv2.putText(display_frame, f"Student: {student_name}", (120, 290),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(display_frame, f"ID: {self.current_student_id}", (150, 320),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Checkmarks
                cv2.putText(display_frame, "QR + Face + Fingerprint", (80, 360),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                # Auto-reset after 3 seconds
                if self.success_display_time:
                    elapsed = (datetime.now() - self.success_display_time).total_seconds()
                    remaining = int(3 - elapsed)
                    if remaining > 0:
                        cv2.putText(display_frame, f"Next student in {remaining}s...", (150, 400),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    else:
                        # Reset after 3 seconds
                        self.reset_authentication()
                        self.success_display_time = None
                           
            elif self.current_stage == "SUCCESS":
                # Green overlay for success
                overlay = display_frame.copy()
                cv2.rectangle(overlay, (0, 0), (display_frame.shape[1], display_frame.shape[0]), (0, 255, 0), -1)
                cv2.addWeighted(overlay, 0.3, display_frame, 0.7, 0, display_frame)
                
                # Get student name
                student_data = self.get_student(self.current_student_id)
                student_name = student_data.get('name', 'Unknown') if student_data else 'Unknown'
                
                # Large success message
                cv2.putText(display_frame, "ATTENDANCE MARKED!", (60, 180),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                cv2.putText(display_frame, "SUCCESS!", (180, 240),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
                
                # Student details
                cv2.putText(display_frame, f"Student: {student_name}", (120, 290),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(display_frame, f"ID: {self.current_student_id}", (150, 320),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Checkmarks
                cv2.putText(display_frame, "QR \u2713  Face \u2713  Fingerprint \u2713", (80, 360),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                # Auto-reset after 3 seconds
                if self.success_display_time:
                    elapsed = (datetime.now() - self.success_display_time).total_seconds()
                    remaining = int(3 - elapsed)
                    if remaining > 0:
                        cv2.putText(display_frame, f"Next student in {remaining}s...", (150, 400),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    else:
                        # Reset after 3 seconds
                        self.reset_authentication()
                        self.success_display_time = None
            
            # Common overlays
            cv2.putText(display_frame, f"Time: {datetime.now().strftime('%H:%M:%S')}", 
                       (10, display_frame.shape[0] - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(display_frame, "Press 'r' to reset | 'q' to quit", 
                       (10, display_frame.shape[0] - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # Show frame
            cv2.imshow('Multi-Factor Attendance System', display_frame)
            
            # Handle key press
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                self.reset_authentication()
                input_text = ""
                self.fingerprint_input = ""
            elif key == ord(' '):  # Space bar
                if self.current_stage == "FACIAL":
                    self.process_facial_verification(frame)
            elif key == 13:  # ENTER key
                if self.current_stage == "QR_SCAN" and input_text:
                    self.process_qr_code(input_text)
                    input_text = ""
                elif self.current_stage == "FINGERPRINT" and self.fingerprint_input:
                    self.process_fingerprint_verification()
                    self.fingerprint_input = ""
            elif key == 8 or key == 127:  # Backspace
                if self.current_stage == "QR_SCAN":
                    input_text = input_text[:-1]
                elif self.current_stage == "FINGERPRINT":
                    self.fingerprint_input = self.fingerprint_input[:-1]
            elif 32 <= key <= 126:  # Printable characters
                if self.current_stage == "QR_SCAN":
                    input_text += chr(key).upper()
                elif self.current_stage == "FINGERPRINT":
                    self.fingerprint_input += chr(key).upper()
        
        # Check if we need to restart the loop (after fingerprint verification)
        if self.running and self.current_stage == "QR_SCAN":
            # Restart camera for next student
            self.camera = None  # Reset camera reference
            return self.run()
        
        # Clean up camera resources
        if self.camera:
            self.camera.release()
            self.camera = None
        cv2.destroyAllWindows()


def main():
    """Main entry point"""
    print("\n🚀 Starting Multi-Factor Attendance System...")
    app = SimpleAttendanceApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("✅ System closed")


if __name__ == "__main__":
    main()
