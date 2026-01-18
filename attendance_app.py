#!/usr/bin/env python3
"""
DESKTOP ATTENDANCE MARKING APPLICATION + WEB KIOSK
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
from flask import Flask, send_from_directory, jsonify, request
from threading import Thread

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
            
            # Threshold set to 0.40 (40%) for accurate identity verification
            if confidence > 0.40:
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
        
        # Create named window and set focus
        cv2.namedWindow('Multi-Factor Attendance System', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty('Multi-Factor Attendance System', cv2.WND_PROP_TOPMOST, 1)
        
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
            
            # Handle key press (increase wait time for better key capture)
            key = cv2.waitKey(30) & 0xFF
            if key == ord('q') or key == ord('Q'):
                print("\n🚪 Quitting application...")
                break
            elif key == ord('r') or key == ord('R'):
                print("\n🔄 Resetting authentication...")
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
    """Main entry point - runs both desktop app and Flask server"""
    print("\n🚀 Starting Multi-Factor Attendance System...")
    print("📱 Web Kiosk: http://localhost:8080/kiosk")
    print("📋 Registration: http://localhost:8080/frontend/student-registration.html")
    
    # Create Flask app for Kiosk UI
    flask_app = Flask(__name__, 
                     static_folder=os.path.join(os.path.dirname(__file__), 'kiosk'),
                     static_url_path='/kiosk')
    
    # Serve kiosk
    @flask_app.route('/kiosk')
    def kiosk():
        """Serve the kiosk UI"""
        return send_from_directory(flask_app.static_folder, 'index.html')
    
    @flask_app.route('/kiosk/<path:filename>')
    def serve_kiosk_static(filename):
        """Serve kiosk static files"""
        return send_from_directory(flask_app.static_folder, filename)
    
    # Serve frontend folder
    frontend_path = os.path.join(os.path.dirname(__file__), 'frontend')
    
    @flask_app.route('/frontend/<path:filename>')
    def serve_frontend(filename):
        """Serve frontend files"""
        return send_from_directory(frontend_path, filename)
    
    @flask_app.route('/')
    def index():
        """Serve the main attendance UI"""
        return send_from_directory(os.path.dirname(__file__), 'attendance_ui.html')
    
    @flask_app.route('/api/status', methods=['GET'])
    def get_status():
        """Get current system status and stage"""
        try:
            stage = app.current_stage
            student_id = app.current_student_id
            
            status = {
                'success': True,
                'stage': stage,
                'student_id': student_id,
                'student_name': None,
                'student_course': None,
                'error': None
            }
            
            # If we have a student ID, get their info
            if student_id:
                try:
                    conn = mysql.connector.connect(
                        host='localhost',
                        user='root',
                        password='',
                        database='tess_db',
                        port=3307
                    )
                    cursor = conn.cursor(dictionary=True)
                    cursor.execute('SELECT name, department FROM students WHERE student_id = %s', (student_id,))
                    student = cursor.fetchone()
                    cursor.close()
                    conn.close()
                    
                    if student:
                        status['student_name'] = student['name']
                        status['student_course'] = student['department']
                except Exception as e:
                    print(f"Error fetching student info: {e}")
            
            return jsonify(status), 200
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    # API Endpoints
    @flask_app.route('/api/register-student', methods=['POST'])
    def register_student():
        """Register a student"""
        try:
            data = request.get_json()
            
            student_id = data.get('student_id', '').upper()
            name = data.get('name', '')
            department = data.get('department', '')
            email = data.get('email', '')
            phone = data.get('phone', '')
            fingerprint = data.get('fingerprint', '')
            
            if not all([student_id, name, department]):
                return jsonify({'success': False, 'error': 'Missing required fields'}), 400
            
            # Connect to database
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='tess_db',
                port=3307
            )
            cursor = conn.cursor()
            
            # Check if student already exists
            cursor.execute('SELECT student_id FROM students WHERE student_id = %s', (student_id,))
            if cursor.fetchone():
                cursor.close()
                conn.close()
                return jsonify({'success': False, 'error': 'Student ID already exists'}), 400
            
            # Insert student
            cursor.execute("""
                INSERT INTO students (student_id, name, department, email, phone, roll_number)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (student_id, name, department, email, phone, student_id))
            
            # Insert fingerprint if provided
            if fingerprint and fingerprint != 'not_enrolled':
                cursor.execute("""
                    INSERT INTO fingerprints (student_id, template)
                    VALUES (%s, %s)
                """, (student_id, fingerprint.encode() if isinstance(fingerprint, str) else fingerprint))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return jsonify({'success': True, 'message': 'Student registered successfully'}), 201
            
        except Exception as e:
            print(f"Error registering student: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @flask_app.route('/api/students', methods=['GET'])
    def get_students():
        """Get students"""
        try:
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='tess_db',
                port=3307
            )
            cursor = conn.cursor(dictionary=True)
            
            student_id = request.args.get('id')
            if student_id:
                cursor.execute('SELECT * FROM students WHERE student_id = %s', (student_id.upper(),))
                result = cursor.fetchone()
                cursor.close()
                conn.close()
                
                if result:
                    return jsonify({'success': True, 'students': [result]})
                else:
                    return jsonify({'success': False, 'students': []})
            
            cursor.execute('SELECT * FROM students')
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            
            return jsonify({'success': True, 'students': results})
            
        except Exception as e:
            print(f"Error fetching students: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @flask_app.route('/api/attendance', methods=['GET', 'POST'])
    def attendance():
        """Get or record attendance"""
        if request.method == 'GET':
            # Get attendance records
            try:
                conn = mysql.connector.connect(
                    host='localhost',
                    user='root',
                    password='',
                    database='tess_db',
                    port=3307
                )
                cursor = conn.cursor(dictionary=True)
                
                # Get query parameters
                student_id = request.args.get('student_id')
                limit = int(request.args.get('limit', 100))
                date_filter = request.args.get('date', 'all')
                
                # Build query
                query = "SELECT a.*, s.name, s.department FROM attendance a LEFT JOIN students s ON a.student_id = s.student_id"
                conditions = []
                params = []
                
                if student_id:
                    conditions.append("a.student_id = %s")
                    params.append(student_id.upper())
                
                if date_filter == 'today':
                    conditions.append("DATE(a.marked_at) = CURDATE()")
                elif date_filter == 'week':
                    conditions.append("a.marked_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)")
                elif date_filter == 'month':
                    conditions.append("a.marked_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)")
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
                
                query += " ORDER BY a.marked_at DESC LIMIT %s"
                params.append(limit)
                
                cursor.execute(query, tuple(params))
                records = cursor.fetchall()
                
                # Convert datetime to string
                for record in records:
                    if record.get('marked_at'):
                        record['marked_at'] = record['marked_at'].strftime('%Y-%m-%d %H:%M:%S')
                
                cursor.close()
                conn.close()
                
                return jsonify({'success': True, 'records': records, 'total': len(records)}), 200
                
            except Exception as e:
                print(f"Error fetching attendance: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        else:  # POST - Record attendance
            try:
                data = request.get_json()
                
                student_id = data.get('student_id', '').upper()
                fingerprint_code = data.get('fingerprint_code', '')
                
                if not student_id or not fingerprint_code:
                    return jsonify({'success': False, 'message': 'Missing required fields'}), 400
                
                # Connect to database
                conn = mysql.connector.connect(
                    host='localhost',
                    user='root',
                    password='',
                    database='tess_db',
                    port=3307
                )
                cursor = conn.cursor(dictionary=True)
                
                # Check if student exists
                cursor.execute('SELECT student_id, name FROM students WHERE student_id = %s', (student_id,))
                student = cursor.fetchone()
                
                if not student:
                    cursor.close()
                    conn.close()
                    return jsonify({'success': False, 'message': 'Student not found'}), 404
                
                # Verify fingerprint
                cursor.execute('SELECT template FROM fingerprints WHERE student_id = %s', (student_id,))
                fingerprint = cursor.fetchone()
                
                if not fingerprint:
                    cursor.close()
                    conn.close()
                    return jsonify({'success': False, 'message': 'Fingerprint not enrolled'}), 400
                
                # Simple hash matching (same as frontend)
                def simple_hash(s):
                    hash_val = 0
                    for char in s:
                        hash_val = ((hash_val << 5) - hash_val) + ord(char)
                        hash_val = hash_val & 0xffffffff
                    return 'FP_' + format(abs(hash_val), 'x')
                
                hashed_input = simple_hash(fingerprint_code)
                stored_hash = fingerprint['template'].decode() if isinstance(fingerprint['template'], bytes) else str(fingerprint['template'])
                
                if hashed_input != stored_hash:
                    cursor.close()
                    conn.close()
                    return jsonify({'success': False, 'message': 'Fingerprint verification failed'}), 401
                
                # Check if already marked today
                today = datetime.now().strftime('%Y-%m-%d')
                cursor.execute("""
                    SELECT id FROM attendance 
                    WHERE student_id = %s AND DATE(marked_at) = %s
                """, (student_id, today))
                
                if cursor.fetchone():
                    cursor.close()
                    conn.close()
                    return jsonify({'success': True, 'message': 'Already marked today'}), 200
                
                # Mark attendance
                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                cursor.execute("""
                    INSERT INTO attendance (student_id, marked_at, status, method)
                    VALUES (%s, %s, 'present', 'kiosk')
                """, (student_id, now))
                
                conn.commit()
                cursor.close()
                conn.close()
                
                return jsonify({'success': True, 'message': f'Attendance recorded for {student["name"]}'}), 200
                
            except Exception as e:
                print(f"Error recording attendance: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
    
    @flask_app.route('/api/verify-face', methods=['POST'])
    def verify_face():
        """Verify face matches student using facial recognition"""
        try:
            data = request.get_json()
            
            student_id = data.get('student_id', '').upper()
            face_image = data.get('face_image', '')
            
            print(f"🔍 Verify face request: student_id={student_id}, image_length={len(face_image) if face_image else 0}")
            
            if not student_id or not face_image:
                return jsonify({'success': False, 'verified': False, 'error': 'Missing required fields'}), 400
            
            # Check if student exists
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='tess_db',
                port=3307
            )
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT student_id, name FROM students WHERE student_id = %s', (student_id,))
            student = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if not student:
                return jsonify({'success': False, 'verified': False, 'error': 'Student not found'}), 404
            
            # TODO: Add actual facial recognition here
            # For now, return success only if student exists (strict verification)
            # In production, this should use the facial recognition model from backend/model.py
            
            # Import facial recognition if available
            try:
                sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
                from backend.model import extract_embedding_for_image, predict_with_model, load_model_if_exists
                import base64
                import io
                from PIL import Image
                
                # Decode base64 image
                image_data = base64.b64decode(face_image)
                image = Image.open(io.BytesIO(image_data))
                image_np = np.array(image)
                
                # Convert RGB to BGR for OpenCV
                if len(image_np.shape) == 3 and image_np.shape[2] == 3:
                    image_np = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
                
                # Extract embedding
                embedding = extract_embedding_for_image(image_np)
                
                if embedding is None:
                    return jsonify({'success': False, 'verified': False, 'error': 'No face detected'}), 400
                
                # Load model and predict
                model = load_model_if_exists()
                
                if model is None:
                    return jsonify({'success': False, 'verified': False, 'error': 'Model not trained'}), 500
                
                label, confidence = predict_with_model(model, embedding)
                detected_id = str(label)
                
                # Check if detected face matches student ID (40% threshold for accuracy)
                if detected_id == student_id and confidence > 0.40:
                    return jsonify({
                        'success': True,
                        'verified': True,
                        'confidence': f'{int(confidence * 100)}%',
                        'detected_id': detected_id
                    }), 200
                else:
                    return jsonify({
                        'success': False,
                        'verified': False,
                        'error': f'Face mismatch. Expected: {student_id}, Detected: {detected_id}',
                        'confidence': f'{int(confidence * 100)}%'
                    }), 401
                    
            except Exception as e:
                import traceback
                print(f"Facial recognition error: {e}")
                print(traceback.format_exc())
                # If facial recognition fails, reject the verification
                return jsonify({'success': False, 'verified': False, 'error': f'Facial recognition unavailable: {str(e)}'}), 500
            
        except Exception as e:
            import traceback
            print(f"Error verifying face: {e}")
            print(traceback.format_exc())
            return jsonify({'success': False, 'verified': False, 'error': str(e)}), 500
    
    @flask_app.route('/api/analytics', methods=['GET'])
    def get_analytics():
        """Get attendance analytics and statistics"""
        try:
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='tess_db',
                port=3307
            )
            cursor = conn.cursor(dictionary=True)
            
            # Total students
            cursor.execute("SELECT COUNT(*) as total FROM students")
            total_students = cursor.fetchone()['total']
            
            # Today's attendance
            cursor.execute("SELECT COUNT(*) as total FROM attendance WHERE DATE(marked_at) = CURDATE()")
            present_today = cursor.fetchone()['total']
            
            # This week's attendance
            cursor.execute("SELECT COUNT(*) as total FROM attendance WHERE marked_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)")
            week_attendance = cursor.fetchone()['total']
            
            # Late arrivals (after 9:30 AM)
            cursor.execute("SELECT COUNT(*) as total FROM attendance WHERE DATE(marked_at) = CURDATE() AND TIME(marked_at) > '09:30:00'")
            late_today = cursor.fetchone()['total']
            
            # Absent today
            absent_today = max(0, total_students - present_today)
            
            # Attendance rate
            attendance_rate = round((present_today / total_students * 100) if total_students > 0 else 0, 2)
            
            # Top attendees this week
            cursor.execute("""
                SELECT s.student_id, s.name, COUNT(*) as count 
                FROM attendance a 
                JOIN students s ON a.student_id = s.student_id
                WHERE a.marked_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                GROUP BY s.student_id, s.name 
                ORDER BY count DESC 
                LIMIT 5
            """)
            top_attendees = cursor.fetchall()
            
            # Recent attendance
            cursor.execute("""
                SELECT a.*, s.name, s.department 
                FROM attendance a 
                JOIN students s ON a.student_id = s.student_id
                ORDER BY a.marked_at DESC 
                LIMIT 10
            """)
            recent = cursor.fetchall()
            
            # Convert datetime to string
            for record in recent:
                if record.get('marked_at'):
                    record['marked_at'] = record['marked_at'].strftime('%Y-%m-%d %H:%M:%S')
            
            cursor.close()
            conn.close()
            
            return jsonify({
                'success': True,
                'total_students': total_students,
                'present_today': present_today,
                'absent_today': absent_today,
                'late_today': late_today,
                'week_attendance': week_attendance,
                'attendance_rate': attendance_rate,
                'top_attendees': top_attendees,
                'recent_attendance': recent
            }), 200
            
        except Exception as e:
            print(f"Error fetching analytics: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @flask_app.route('/api/statistics', methods=['GET'])
    def get_statistics():
        """Get detailed statistics"""
        try:
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='tess_db',
                port=3307
            )
            cursor = conn.cursor(dictionary=True)
            
            # Daily attendance for last 7 days
            cursor.execute("""
                SELECT DATE(marked_at) as date, COUNT(*) as count
                FROM attendance
                WHERE marked_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                GROUP BY DATE(marked_at)
                ORDER BY date
            """)
            daily_stats = cursor.fetchall()
            
            # Convert date to string
            for stat in daily_stats:
                if stat.get('date'):
                    stat['date'] = stat['date'].strftime('%Y-%m-%d')
            
            # Attendance by method
            cursor.execute("""
                SELECT method, COUNT(*) as count
                FROM attendance
                WHERE DATE(marked_at) = CURDATE()
                GROUP BY method
            """)
            by_method = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return jsonify({
                'success': True,
                'daily_stats': daily_stats,
                'by_method': by_method
            }), 200
            
        except Exception as e:
            print(f"Error fetching statistics: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    # Start Flask in background thread
    def run_flask():
        flask_app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)
    
    flask_thread = Thread(target=run_flask, daemon=True)
    flask_thread.start()
    time.sleep(2)  # Give Flask time to start
    
    # Run desktop app in main thread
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
