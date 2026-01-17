"""
Flask API Server for Team Chaos Attendance System
Exposes backend validation logic through REST APIs
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Add backend directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

# Import backend modules
from multi_factor_verifier import MultiFactorVerifier
from anomaly_detector import detect_anomalies
from student_database import STUDENT_DATABASE, get_student, get_all_students, is_student_enrolled
from IDcard.id_card_validator import IDCardValidator
from fingerprint_auth.fingerprint_validator import FingerprintValidator

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Initialize validators
multi_factor_verifier = MultiFactorVerifier()
id_card_validator = IDCardValidator()
fingerprint_validator = FingerprintValidator()


# =====================================
# Health Check
# =====================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if API server is running"""
    return jsonify({
        'status': 'healthy',
        'message': 'Team Chaos API Server is running',
        'version': '1.0'
    })


# =====================================
# Student Management APIs
# =====================================

@app.route('/api/students', methods=['GET'])
def get_all_students_api():
    """Get all enrolled students"""
    try:
        students = get_all_students()
        return jsonify({
            'success': True,
            'count': len(students),
            'students': students
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/students/<student_id>', methods=['GET'])
def get_student_api(student_id):
    """Get specific student by ID"""
    try:
        student = get_student(student_id)
        if student:
            return jsonify({
                'success': True,
                'student': student
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Student {student_id} not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/students/<student_id>/enrolled', methods=['GET'])
def check_enrollment_api(student_id):
    """Check if student is enrolled"""
    try:
        enrolled = is_student_enrolled(student_id)
        return jsonify({
            'success': True,
            'student_id': student_id,
            'enrolled': enrolled
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================
# Multi-Factor Verification APIs
# =====================================

@app.route('/api/verify-attendance', methods=['POST'])
def verify_attendance_api():
    """
    Verify attendance using multi-factor authentication
    
    Request Body:
    {
        "qr_id": "A101",
        "face_id": "A101",
        "fingerprint_id": "A101",
        "fingerprint_quality": 85,
        "liveness_passed": true,
        "device_id": "D1" (optional)
    }
    """
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['qr_id', 'face_id', 'fingerprint_id', 'fingerprint_quality', 'liveness_passed']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Perform verification
        result = multi_factor_verifier.verify_attendance(
            face_id=data['face_id'],
            qr_id=data['qr_id'],
            fingerprint_id=data['fingerprint_id'],
            device_id=data.get('device_id', 'D1'),
            fingerprint_quality=data['fingerprint_quality'],
            liveness_check=data['liveness_passed']
        )
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/verify-attendance/batch', methods=['POST'])
def batch_verify_attendance_api():
    """
    Batch verify multiple attendance records
    
    Request Body:
    {
        "records": [
            {
                "qr_id": "A101",
                "face_id": "A101",
                "fingerprint_id": "A101",
                "fingerprint_quality": 90,
                "liveness_passed": true
            },
            ...
        ]
    }
    """
    try:
        data = request.json
        
        if 'records' not in data or not isinstance(data['records'], list):
            return jsonify({
                'success': False,
                'error': 'Invalid request format. Expected "records" array.'
            }), 400
        
        results = multi_factor_verifier.batch_verify(data['records'])
        
        return jsonify({
            'success': True,
            'total': len(results),
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics_api():
    """Get verification statistics"""
    try:
        stats = multi_factor_verifier.get_statistics()
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/report', methods=['GET'])
def generate_report_api():
    """Generate comprehensive verification report"""
    try:
        report = multi_factor_verifier.generate_report()
        return jsonify({
            'success': True,
            'report': report
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================
# ID Card Validation APIs
# =====================================

@app.route('/api/validate-idcard', methods=['POST'])
def validate_idcard_api():
    """
    Validate ID card (QR code)
    
    Request Body:
    {
        "qr_code": "A101",
        "device_id": "D1" (optional)
    }
    """
    try:
        data = request.json
        
        if 'qr_code' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: qr_code'
            }), 400
        
        result = id_card_validator.verify_id_card(
            qr_code=data['qr_code'],
            device_id=data.get('device_id', 'D1')
        )
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================
# Fingerprint Validation APIs
# =====================================

@app.route('/api/validate-fingerprint', methods=['POST'])
def validate_fingerprint_api():
    """
    Validate fingerprint biometric
    
    Request Body:
    {
        "student_id": "A101",
        "fingerprint_quality": 85,
        "liveness_passed": true
    }
    """
    try:
        data = request.json
        
        required_fields = ['student_id', 'fingerprint_quality', 'liveness_passed']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Convert quality to boolean for is_good_scan
        is_good_scan = data['fingerprint_quality'] >= 60
        
        result = fingerprint_validator.verify_fingerprint(
            student_id=data['student_id'],
            is_good_scan=is_good_scan,
            is_live=data['liveness_passed']
        )
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================
# Anomaly Detection APIs
# =====================================

@app.route('/api/detect-anomalies', methods=['POST'])
def detect_anomalies_api():
    """
    Detect anomalies in attendance records
    
    Request Body:
    {
        "records": [
            {
                "student_id": "A101",
                "timestamp": "2026-01-16T09:00:00",
                "location": "Building A - Room 301",
                "device_id": "D1"
            },
            ...
        ]
    }
    """
    try:
        data = request.json
        
        if 'records' not in data or not isinstance(data['records'], list):
            return jsonify({
                'success': False,
                'error': 'Invalid request format. Expected "records" array.'
            }), 400
        
        result = detect_anomalies(data['records'])
        
        # Calculate summary statistics
        total_records = len(data['records'])
        anomalies_detected = len(result.get('anomalies', []))
        anomaly_rate = (anomalies_detected / total_records * 100) if total_records > 0 else 0
        
        return jsonify({
            'success': True,
            'summary': {
                'total_records': total_records,
                'anomalies_detected': anomalies_detected,
                'anomaly_rate': round(anomaly_rate, 2),
                'highest_risk_score': result.get('highest_risk_score', 0)
            },
            'anomalies': result.get('anomalies', []),
            'detailed_results': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# =====================================
# Zero-Trust Kiosk APIs
# =====================================

# In-memory session store (for demo purposes)
kiosk_sessions = {}

@app.route('/api/kiosk/verify-qr', methods=['POST'])
def verify_qr():
    """
    Step 1: Verify QR code and start session
    
    Request: { "qr_code": "001" }
    Response: { "session_token": "...", "next_step": "face" }
    """
    try:
        data = request.json
        qr_code = data.get('qr_code', '').strip()
        
        if not qr_code:
            return jsonify({
                'success': False,
                'error': 'QR code is required'
            }), 400
        
        # Check if student exists
        student = get_student(qr_code)
        if not student:
            return jsonify({
                'success': False,
                'error': 'Invalid QR code'
            }), 401
        
        # Create session
        import uuid
        session_token = str(uuid.uuid4())
        kiosk_sessions[session_token] = {
            'student_id': qr_code,
            'qr_verified': True,
            'face_verified': False,
            'fingerprint_verified': False,
            'student_name': student['name']
        }
        
        return jsonify({
            'success': True,
            'session_token': session_token,
            'next_step': 'face',
            'message': f'QR verified for {student["name"]}'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/kiosk/verify-face', methods=['POST'])
def verify_face():
    """
    Step 2: Verify face capture
    
    Request: { "face_image": "data:image/jpeg;base64,..." }
    Headers: { "Authorization": "Bearer <session_token>" }
    Response: { "next_step": "fingerprint" }
    """
    try:
        # Get session token
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': 'Missing or invalid authorization token'
            }), 401
        
        session_token = auth_header.replace('Bearer ', '')
        session = kiosk_sessions.get(session_token)
        
        if not session:
            return jsonify({
                'success': False,
                'error': 'Invalid or expired session'
            }), 401
        
        if not session.get('qr_verified'):
            return jsonify({
                'success': False,
                'error': 'QR verification required first'
            }), 400
        
        # For demo: accept any face image
        data = request.json
        face_image = data.get('face_image', '')
        
        if not face_image:
            return jsonify({
                'success': False,
                'error': 'Face image is required'
            }), 400
        
        # Update session
        session['face_verified'] = True
        
        return jsonify({
            'success': True,
            'next_step': 'fingerprint',
            'message': 'Face verified successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/kiosk/verify-fingerprint', methods=['POST'])
def verify_fingerprint():
    """
    Step 3: Verify fingerprint and complete attendance
    
    Request: { "fingerprint_code": "12345" }
    Headers: { "Authorization": "Bearer <session_token>" }
    Response: { "status": "complete", "display_msg": "..." }
    """
    try:
        # Get session token
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': 'Missing or invalid authorization token'
            }), 401
        
        session_token = auth_header.replace('Bearer ', '')
        session = kiosk_sessions.get(session_token)
        
        if not session:
            return jsonify({
                'success': False,
                'error': 'Invalid or expired session'
            }), 401
        
        if not session.get('face_verified'):
            return jsonify({
                'success': False,
                'error': 'Face verification required first'
            }), 400
        
        # Get fingerprint code
        data = request.json
        fingerprint_code = data.get('fingerprint_code', '').strip()
        
        if not fingerprint_code:
            return jsonify({
                'success': False,
                'error': 'Fingerprint code is required'
            }), 400
        
        # For demo: accept specific codes
        valid_codes = ['12345', '67890', '11111']
        if fingerprint_code not in valid_codes:
            return jsonify({
                'success': False,
                'error': 'Invalid fingerprint'
            }), 401
        
        # Mark attendance complete
        session['fingerprint_verified'] = True
        student_name = session.get('student_name', 'Student')
        
        # Clean up session
        del kiosk_sessions[session_token]
        
        return jsonify({
            'success': True,
            'status': 'complete',
            'display_msg': f'✅ Attendance Recorded\n\nWelcome, {student_name}!\nAll verifications passed.',
            'student_name': student_name
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/kiosk/health', methods=['GET'])
def kiosk_health():
    """Check if kiosk API is available"""
    return jsonify({
        'status': 'healthy',
        'message': 'Kiosk API is ready',
        'active_sessions': len(kiosk_sessions)
    })


# =====================================
# Error Handlers
# =====================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


# =====================================
# Server Entry Point
# =====================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  TEAM CHAOS API SERVER")
    print("  Multi-Factor Attendance Verification System")
    print("="*60)
    print(f"\n  Server starting on: http://localhost:5000")
    print(f"  Health check: http://localhost:5000/api/health")
    print(f"  API documentation: See API_INTEGRATION.md")
    print("\n" + "="*60 + "\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
