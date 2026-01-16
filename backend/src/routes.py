"""
TESS - API Routes
Backend API endpoints for the attendance management system
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from functools import wraps
import jwt

# Import configuration
from config import get_config
config = get_config()

# Import analytics module
from analytics import AttendanceAnalytics, AnomalyDetector, ReportGenerator

# This would import from other modules in the project
# from .database import db_session
# from .facial_recognition import recognize_face
# from .biometric_auth import verify_fingerprint, verify_id_card

# Create blueprints
api = Blueprint('api', __name__)
analytics_api = Blueprint('analytics', __name__, url_prefix='/api/analytics')

# Database connection placeholder
# This would be properly initialized in main.py
db_connection = None


# Decorator for JWT authentication (placeholder)
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # In production, verify JWT token here
            # data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            pass
        except:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(*args, **kwargs)
    
    return decorated


# ==================== Analytics Routes ====================
# Person 5 - Analytics & Reporting API Endpoints

@analytics_api.route('/overview', methods=['GET'])
# @token_required  # Disabled for demo
def get_analytics_overview():
    """
    Get overall analytics overview
    GET /api/analytics/overview
    """
    try:
        analytics_engine = AttendanceAnalytics(db_connection)
        
        # Get summary statistics
        overview = {
            'total_students': 1234,  # Would query from database
            'total_courses': 42,
            'average_attendance': 87.5,
            'at_risk_students': 23,
            'period': {
                'start': (datetime.now() - timedelta(days=30)).isoformat(),
                'end': datetime.now().isoformat()
            }
        }
        
        return jsonify({
            'success': True,
            'data': overview
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/student/<student_id>', methods=['GET'])
# @token_required  # Disabled for demo
def get_student_analytics(student_id):
    """
    Get comprehensive analytics for a specific student
    GET /api/analytics/student/<student_id>
    Query params: start_date, end_date (optional)
    """
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        
        analytics_engine = AttendanceAnalytics(db_connection)
        summary = analytics_engine.get_student_attendance_summary(
            student_id, start_date, end_date
        )
        trends = analytics_engine.calculate_attendance_trends(student_id)
        
        return jsonify({
            'success': True,
            'data': {
                'summary': summary,
                'trends': trends
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/course/<course_id>', methods=['GET'])
@token_required
def get_course_analytics(course_id):
    """
    Get comprehensive analytics for a specific course
    GET /api/analytics/course/<course_id>
    Query params: start_date, end_date (optional)
    """
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        
        analytics_engine = AttendanceAnalytics(db_connection)
        stats = analytics_engine.get_course_statistics(
            course_id, start_date, end_date
        )
        
        return jsonify({
            'success': True,
            'data': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/course/<course_id>/session', methods=['GET'])
@token_required
def get_class_session_analytics(course_id):
    """
    Get attendance for a specific class session
    GET /api/analytics/course/<course_id>/session
    Query params: date (optional, defaults to today)
    """
    try:
        date_str = request.args.get('date')
        date = datetime.fromisoformat(date_str) if date_str else datetime.now()
        
        analytics_engine = AttendanceAnalytics(db_connection)
        summary = analytics_engine.get_class_attendance_summary(course_id, date)
        
        return jsonify({
            'success': True,
            'data': summary
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/trends', methods=['GET'])
@token_required
def get_attendance_trends():
    """
    Get attendance trends across the system
    GET /api/analytics/trends
    Query params: period_days (default: 30)
    """
    try:
        period_days = int(request.args.get('period_days', 30))
        
        # Would aggregate trends from database
        trends_data = {
            'period_days': period_days,
            'daily_trends': [],
            'course_trends': [],
            'department_trends': []
        }
        
        return jsonify({
            'success': True,
            'data': trends_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/at-risk-students', methods=['GET'])
@token_required
def get_at_risk_students():
    """
    Get list of students below attendance threshold
    GET /api/analytics/at-risk-students
    Query params: threshold (default: 75.0), period_days (default: 30)
    """
    try:
        threshold = float(request.args.get('threshold', 75.0))
        period_days = int(request.args.get('period_days', 30))
        
        analytics_engine = AttendanceAnalytics(db_connection)
        at_risk = analytics_engine.identify_at_risk_students(threshold, period_days)
        
        return jsonify({
            'success': True,
            'data': {
                'threshold': threshold,
                'period_days': period_days,
                'count': len(at_risk),
                'students': at_risk
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/department/<department_id>', methods=['GET'])
@token_required
def get_department_analytics(department_id):
    """
    Get comprehensive department-level analytics
    GET /api/analytics/department/<department_id>
    Query params: start_date, end_date (optional)
    """
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        
        analytics_engine = AttendanceAnalytics(db_connection)
        report = analytics_engine.generate_department_report(
            department_id, start_date, end_date
        )
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== Anomaly Detection Routes ====================

@analytics_api.route('/anomalies', methods=['GET'])
# @token_required  # Disabled for demo
def get_anomalies():
    """
    Get detected anomalies
    GET /api/analytics/anomalies
    Query params: start_date, end_date (optional)
    """
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        
        anomaly_detector = AnomalyDetector(db_connection)
        report = anomaly_detector.generate_anomaly_report(start_date, end_date)
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/anomalies/student/<student_id>', methods=['GET'])
@token_required
def get_student_anomalies(student_id):
    """
    Get anomalies for a specific student
    GET /api/analytics/anomalies/student/<student_id>
    Query params: period_days (default: 30)
    """
    try:
        period_days = int(request.args.get('period_days', 30))
        
        anomaly_detector = AnomalyDetector(db_connection)
        anomalies = anomaly_detector.detect_attendance_anomalies(
            student_id, period_days
        )
        
        return jsonify({
            'success': True,
            'data': {
                'student_id': student_id,
                'period_days': period_days,
                'anomalies': anomalies
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/anomalies/course/<course_id>', methods=['GET'])
@token_required
def get_course_anomalies(course_id):
    """
    Get anomalies for a specific course
    GET /api/analytics/anomalies/course/<course_id>
    Query params: period_days (default: 30)
    """
    try:
        period_days = int(request.args.get('period_days', 30))
        
        anomaly_detector = AnomalyDetector(db_connection)
        anomalies = anomaly_detector.detect_class_anomalies(
            course_id, period_days
        )
        
        return jsonify({
            'success': True,
            'data': {
                'course_id': course_id,
                'period_days': period_days,
                'anomalies': anomalies
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/anomalies/scan', methods=['POST'])
@token_required
def scan_for_anomalies():
    """
    Trigger anomaly detection scan
    POST /api/analytics/anomalies/scan
    """
    try:
        anomaly_detector = AnomalyDetector(db_connection)
        
        # Run comprehensive scan
        report = anomaly_detector.generate_anomaly_report()
        
        return jsonify({
            'success': True,
            'message': 'Anomaly scan completed',
            'data': report
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== Report Generation Routes ====================

@analytics_api.route('/reports/student/<student_id>', methods=['GET'])
@token_required
def generate_student_report(student_id):
    """
    Generate student attendance report
    GET /api/analytics/reports/student/<student_id>
    Query params: format (json, csv, pdf)
    """
    try:
        format_type = request.args.get('format', 'json')
        
        analytics_engine = AttendanceAnalytics(db_connection)
        anomaly_detector = AnomalyDetector(db_connection)
        report_generator = ReportGenerator(analytics_engine, anomaly_detector)
        
        report = report_generator.generate_student_report(student_id, format_type)
        
        if format_type == 'json':
            return jsonify({
                'success': True,
                'data': report
            }), 200
        elif format_type == 'csv':
            return report, 200, {
                'Content-Type': 'text/csv',
                'Content-Disposition': f'attachment; filename=student_{student_id}_report.csv'
            }
        elif format_type == 'pdf':
            return report, 200, {
                'Content-Type': 'application/pdf',
                'Content-Disposition': f'attachment; filename=student_{student_id}_report.pdf'
            }
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/reports/course/<course_id>', methods=['GET'])
@token_required
def generate_course_report(course_id):
    """
    Generate course attendance report
    GET /api/analytics/reports/course/<course_id>
    Query params: format (json, csv, pdf)
    """
    try:
        format_type = request.args.get('format', 'json')
        
        analytics_engine = AttendanceAnalytics(db_connection)
        anomaly_detector = AnomalyDetector(db_connection)
        report_generator = ReportGenerator(analytics_engine, anomaly_detector)
        
        report = report_generator.generate_course_report(course_id, format_type)
        
        if format_type == 'json':
            return jsonify({
                'success': True,
                'data': report
            }), 200
        
        return report, 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/reports/defaulters', methods=['GET'])
@token_required
def generate_defaulters_report():
    """
    Generate defaulters list report
    GET /api/analytics/reports/defaulters
    Query params: threshold (default: 75.0), format (json, csv, pdf)
    """
    try:
        threshold = float(request.args.get('threshold', 75.0))
        format_type = request.args.get('format', 'json')
        
        analytics_engine = AttendanceAnalytics(db_connection)
        anomaly_detector = AnomalyDetector(db_connection)
        report_generator = ReportGenerator(analytics_engine, anomaly_detector)
        
        report = report_generator.generate_defaulter_list(threshold, format_type)
        
        if format_type == 'json':
            return jsonify({
                'success': True,
                'data': report
            }), 200
        
        return report, 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@analytics_api.route('/reports/weekly', methods=['GET'])
@token_required
def generate_weekly_report():
    """
    Generate weekly summary report
    GET /api/analytics/reports/weekly
    Query params: department_id (optional), format (json, csv, pdf)
    """
    try:
        department_id = request.args.get('department_id')
        format_type = request.args.get('format', 'json')
        
        analytics_engine = AttendanceAnalytics(db_connection)
        anomaly_detector = AnomalyDetector(db_connection)
        report_generator = ReportGenerator(analytics_engine, anomaly_detector)
        
        report = report_generator.generate_weekly_summary(department_id, format_type)
        
        if format_type == 'json':
            return jsonify({
                'success': True,
                'data': report
            }), 200
        
        return report, 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== Integrated API Routes (All Persons) ====================

# Import all person modules
from facial_recognition import facial_system
from database import db_connection as database
from biometric_auth import biometric_system

@api.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'modules': {
            'facial_recognition': 'active',
            'database': 'active',
            'biometric_auth': 'active',
            'analytics': 'active'
        }
    }), 200


# ==================== Person 1 - Facial Recognition Routes ====================

@api.route('/face/register', methods=['POST'])
def register_face():
    """
    Register a student's face
    POST /api/face/register
    Body: { student_id, face_image (base64) }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        face_image_b64 = data.get('face_image')
        
        if not student_id or not face_image_b64:
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        # Process image
        face_image = facial_system.process_base64_image(face_image_b64)
        
        # Register face
        result = facial_system.register_face(student_id, face_image)
        
        return jsonify(result), 200 if result['success'] else 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/face/recognize', methods=['POST'])
def recognize_face():
    """
    Recognize a face
    POST /api/face/recognize
    Body: { face_image (base64) }
    """
    try:
        data = request.get_json()
        face_image_b64 = data.get('face_image')
        
        if not face_image_b64:
            return jsonify({
                'success': False,
                'error': 'face_image is required'
            }), 400
        
        # Process image
        face_image = facial_system.process_base64_image(face_image_b64)
        
        # Recognize face
        result = facial_system.recognize_face(face_image)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/face/verify', methods=['POST'])
def verify_face_attendance():
    """
    Verify face for attendance
    POST /api/face/verify
    Body: { student_id, face_image (base64) }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        face_image_b64 = data.get('face_image')
        
        if not student_id or not face_image_b64:
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        # Process image
        face_image = facial_system.process_base64_image(face_image_b64)
        
        # Verify attendance
        result = facial_system.verify_attendance(face_image, student_id)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/face/stats', methods=['GET'])
def get_face_stats():
    """Get facial recognition system stats"""
    try:
        stats = facial_system.get_system_stats()
        return jsonify({
            'success': True,
            'data': stats
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== Person 2 - Database & Backend Routes ====================

@api.route('/students', methods=['GET'])
def get_students():
    """
    Get all students
    GET /api/students
    Query params: department (optional)
    """
    try:
        department = request.args.get('department')
        students = database.get_all_students(department)
        
        return jsonify({
            'success': True,
            'data': {
                'students': students,
                'count': len(students)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/students/<student_id>', methods=['GET'])
def get_student(student_id):
    """Get student by ID"""
    try:
        student = database.get_student(student_id)
        
        if not student:
            return jsonify({
                'success': False,
                'error': 'Student not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': student
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/courses', methods=['GET'])
def get_courses():
    """Get all courses"""
    try:
        courses = database.get_all_courses()
        
        return jsonify({
            'success': True,
            'data': {
                'courses': courses,
                'count': len(courses)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/courses/<course_id>', methods=['GET'])
def get_course(course_id):
    """Get course by ID"""
    try:
        course = database.get_course(course_id)
        
        if not course:
            return jsonify({
                'success': False,
                'error': 'Course not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': course
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/attendance/mark', methods=['POST'])
def mark_attendance():
    """
    Mark attendance
    POST /api/attendance/mark
    Body: { student_id, course_id, verification_method, confidence_score, etc. }
    """
    try:
        data = request.get_json()
        
        required_fields = ['student_id', 'course_id']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        # Mark attendance in database
        result = database.mark_attendance(data)
        
        return jsonify(result), 200 if result['success'] else 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/attendance/student/<student_id>', methods=['GET'])
def get_student_attendance(student_id):
    """
    Get attendance records for a student
    GET /api/attendance/student/<student_id>
    Query params: start_date, end_date (optional)
    """
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        records = database.get_student_attendance(student_id, start_date, end_date)
        
        return jsonify({
            'success': True,
            'data': {
                'records': records,
                'count': len(records)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/database/stats', methods=['GET'])
def get_database_stats():
    """Get database statistics"""
    try:
        stats = database.get_database_stats()
        return jsonify({
            'success': True,
            'data': stats
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== Person 3 - Biometric Authentication Routes ====================

@api.route('/biometric/fingerprint/register', methods=['POST'])
def register_fingerprint():
    """
    Register fingerprint
    POST /api/biometric/fingerprint/register
    Body: { student_id, fingerprint_data }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        fingerprint_data = data.get('fingerprint_data', b'')
        
        if not student_id:
            return jsonify({
                'success': False,
                'error': 'student_id is required'
            }), 400
        
        result = biometric_system.register_fingerprint(student_id, fingerprint_data.encode())
        
        return jsonify(result), 200 if result['success'] else 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/biometric/fingerprint/verify', methods=['POST'])
def verify_fingerprint():
    """
    Verify fingerprint
    POST /api/biometric/fingerprint/verify
    Body: { student_id, fingerprint_data }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        fingerprint_data = data.get('fingerprint_data', b'')
        
        if not student_id:
            return jsonify({
                'success': False,
                'error': 'student_id is required'
            }), 400
        
        result = biometric_system.verify_fingerprint(student_id, fingerprint_data.encode())
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/biometric/idcard/register', methods=['POST'])
def register_id_card():
    """
    Register ID card
    POST /api/biometric/idcard/register
    Body: { student_id, card_number }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        card_number = data.get('card_number')
        
        if not student_id or not card_number:
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        result = biometric_system.register_id_card(student_id, card_number)
        
        return jsonify(result), 200 if result['success'] else 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/biometric/idcard/verify', methods=['POST'])
def verify_id_card():
    """
    Verify ID card
    POST /api/biometric/idcard/verify
    Body: { student_id, card_number }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        card_number = data.get('card_number')
        
        if not student_id or not card_number:
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        result = biometric_system.verify_id_card(student_id, card_number)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/biometric/multi-verify', methods=['POST'])
def multi_factor_verify():
    """
    Multi-factor biometric verification
    POST /api/biometric/multi-verify
    Body: { student_id, verification_methods, verification_data }
    """
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        verification_methods = data.get('verification_methods', [])
        verification_data = data.get('verification_data', {})
        
        if not student_id or not verification_methods:
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        result = biometric_system.multi_factor_verify(
            student_id, 
            verification_methods, 
            verification_data
        )
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api.route('/biometric/stats', methods=['GET'])
def get_biometric_stats():
    """Get biometric system statistics"""
    try:
        stats = biometric_system.get_system_stats()
        return jsonify({
            'success': True,
            'data': stats
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Export blueprints for use in main.py
__all__ = ['api', 'analytics_api']
