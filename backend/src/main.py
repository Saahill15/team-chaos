"""
TESS - Main Flask Application
Team Chaos - Intelligent Attendance Management System
All Modules Integrated: Person 1-5
"""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import os
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

# Import routes
from routes import api, analytics_api

# Import all person modules
from facial_recognition import facial_system, initialize_sample_faces
from database import db_connection
from biometric_auth import biometric_system
from analytics import AttendanceAnalytics

# Initialize systems
print("🚀 Initializing TESS Systems...")
initialize_sample_faces()  # Person 1
analytics_engine = AttendanceAnalytics(db_connection)  # Person 5
print("✅ All systems initialized!")

# Create Flask app
app = Flask(__name__, static_folder='../../frontend')

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['JSON_SORT_KEYS'] = False

# Enable CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:8000", "http://localhost:3000", "http://127.0.0.1:8000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Register blueprints
app.register_blueprint(api, url_prefix='/api')
app.register_blueprint(analytics_api)

# Serve frontend files
@app.route('/')
def index():
    """Serve main dashboard"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/analytics')
def analytics_dashboard():
    """Serve analytics dashboard"""
    return send_from_directory(app.static_folder, 'analytics.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory(app.static_folder, path)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Resource not found',
        'status': 404
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'status': 500
    }), 500

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({
        'success': False,
        'error': 'Unauthorized access',
        'status': 401
    }), 401

# Root endpoint
@app.route('/api')
def api_root():
    """API root endpoint with available routes"""
    return jsonify({
        'message': 'TESS API - Team Chaos',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat(),
        'endpoints': {
            'health': '/api/health',
            'analytics_overview': '/api/analytics/overview',
            'student_analytics': '/api/analytics/student/<student_id>',
            'course_analytics': '/api/analytics/course/<course_id>',
            'anomalies': '/api/analytics/anomalies',
            'reports': '/api/analytics/reports/*'
        },
        'documentation': '/api/docs'
    }), 200

if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║  TESS - Team Chaos Attendance Management System          ║
    ║  🎭 Person 1 - Facial Recognition (Sahil)               ║
    ║  🗄️  Person 2 - Database & Backend API                   ║
    ║  🔐 Person 3 - Biometric Authentication                  ║
    ║  💻 Person 4 - Frontend Dashboard                        ║
    ║  📊 Person 5 - Analytics & Reporting                     ║
    ╚══════════════════════════════════════════════════════════╝
    
    🚀 Server starting...
    🏠 Main Dashboard: http://localhost:5000/
    📊 Analytics Dashboard: http://localhost:5000/analytics
    📡 API Endpoint: http://localhost:5000/api
    
    ⚡ All modules integrated and ready!
    """)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
