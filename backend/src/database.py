"""
TESS - Database Module
Person 2 - Database Schema, Connection & Backend API Support
Provides database connectivity for all modules
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import os


class DatabaseConnection:
    """Simulated database connection for TESS system"""
    
    def __init__(self):
        """Initialize database connection"""
        self.data_path = os.path.join(os.path.dirname(__file__), '..')
        self.students = []
        self.attendance_records = []
        self.courses = []
        self.users = []
        
        print("🗄️ Database Connection Initialized")
        # Sample data loading DISABLED - using fresh database only
        # self._load_sample_data()
    
    def _load_sample_data(self):
        """Load sample data from JSON files"""
        try:
            # Load students
            students_file = os.path.join(self.data_path, 'sample_students.json')
            if os.path.exists(students_file):
                with open(students_file, 'r') as f:
                    data = json.load(f)
                    # Handle both array and object formats
                    if isinstance(data, list):
                        self.students = data
                    else:
                        self.students = data.get('students', [])
                print(f"✅ Loaded {len(self.students)} students")
            
            # Load attendance records
            attendance_file = os.path.join(self.data_path, 'sample_attendance.json')
            if os.path.exists(attendance_file):
                with open(attendance_file, 'r') as f:
                    data = json.load(f)
                    # Handle both array and object formats
                    if isinstance(data, list):
                        self.attendance_records = data
                    else:
                        self.attendance_records = data.get('attendance_records', [])
                print(f"✅ Loaded {len(self.attendance_records)} attendance records")
            
            # Initialize courses
            self._initialize_courses()
            
        except Exception as e:
            print(f"⚠️ Error loading sample data: {e}")
    
    def _initialize_courses(self):
        """Initialize course data"""
        self.courses = [
            {
                'course_id': 'CS101',
                'name': 'Data Structures and Algorithms',
                'department': 'Computer Science',
                'faculty_id': 'FAC001',
                'faculty_name': 'Dr. Smith',
                'schedule': 'Mon, Wed, Fri - 9:00 AM'
            },
            {
                'course_id': 'CS102',
                'name': 'Object-Oriented Programming',
                'department': 'Computer Science',
                'faculty_id': 'FAC002',
                'faculty_name': 'Dr. Johnson',
                'schedule': 'Tue, Thu - 10:30 AM'
            },
            {
                'course_id': 'CS201',
                'name': 'Database Management Systems',
                'department': 'Computer Science',
                'faculty_id': 'FAC003',
                'faculty_name': 'Prof. Williams',
                'schedule': 'Mon, Wed - 2:00 PM'
            },
            {
                'course_id': 'CS202',
                'name': 'Operating Systems',
                'department': 'Computer Science',
                'faculty_id': 'FAC004',
                'faculty_name': 'Dr. Brown',
                'schedule': 'Tue, Thu - 1:00 PM'
            },
            {
                'course_id': 'MATH201',
                'name': 'Linear Algebra',
                'department': 'Mathematics',
                'faculty_id': 'FAC005',
                'faculty_name': 'Dr. Davis',
                'schedule': 'Mon, Wed, Fri - 11:00 AM'
            },
            {
                'course_id': 'ENG101',
                'name': 'Technical Communication',
                'department': 'English',
                'faculty_id': 'FAC006',
                'faculty_name': 'Prof. Wilson',
                'schedule': 'Tue, Thu - 3:30 PM'
            },
            {
                'course_id': 'PHY201',
                'name': 'Physics for Engineers',
                'department': 'Physics',
                'faculty_id': 'FAC007',
                'faculty_name': 'Dr. Taylor',
                'schedule': 'Mon, Wed, Fri - 8:00 AM'
            }
        ]
    
    def get_student(self, student_id: str) -> Optional[Dict]:
        """Get student by ID"""
        for student in self.students:
            if student['student_id'] == student_id:
                return student
        return None
    
    def get_all_students(self, department: Optional[str] = None) -> List[Dict]:
        """Get all students, optionally filtered by department"""
        if department:
            return [s for s in self.students if s['department'] == department]
        return self.students
    
    def get_course(self, course_id: str) -> Optional[Dict]:
        """Get course by ID"""
        for course in self.courses:
            if course['course_id'] == course_id:
                return course
        return None
    
    def get_all_courses(self) -> List[Dict]:
        """Get all courses"""
        return self.courses
    
    def mark_attendance(self, attendance_data: Dict) -> Dict:
        """
        Mark attendance for a student
        
        Args:
            attendance_data: Dictionary containing attendance information
            
        Returns:
            Result of attendance marking
        """
        try:
            # Create attendance record
            record = {
                'record_id': len(self.attendance_records) + 1,
                'student_id': attendance_data['student_id'],
                'course_id': attendance_data['course_id'],
                'timestamp': datetime.now().isoformat(),
                'status': attendance_data.get('status', 'Present'),
                'verification_method': attendance_data.get('verification_method', 'face'),
                'confidence_score': attendance_data.get('confidence_score', 0.95),
                'liveness_passed': attendance_data.get('liveness_passed', True),
                'biometric_verified': attendance_data.get('biometric_verified', True)
            }
            
            # Add to records
            self.attendance_records.append(record)
            
            # Save to file
            self._save_attendance_records()
            
            return {
                'success': True,
                'message': 'Attendance marked successfully',
                'record': record
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_student_attendance(self, student_id: str, 
                              start_date: Optional[str] = None,
                              end_date: Optional[str] = None) -> List[Dict]:
        """Get attendance records for a student"""
        records = [r for r in self.attendance_records if r['student_id'] == student_id]
        
        # Filter by date range if provided
        if start_date and end_date:
            start = datetime.fromisoformat(start_date)
            end = datetime.fromisoformat(end_date)
            records = [r for r in records 
                      if start <= datetime.fromisoformat(r['timestamp']) <= end]
        
        return records
    
    def get_course_attendance(self, course_id: str, 
                             date: Optional[str] = None) -> List[Dict]:
        """Get attendance records for a course"""
        records = [r for r in self.attendance_records if r['course_id'] == course_id]
        
        # Filter by specific date if provided
        if date:
            target_date = datetime.fromisoformat(date).date()
            records = [r for r in records 
                      if datetime.fromisoformat(r['timestamp']).date() == target_date]
        
        return records
    
    def _save_attendance_records(self):
        """Save attendance records to file"""
        try:
            output_file = os.path.join(self.data_path, 'sample_attendance.json')
            with open(output_file, 'w') as f:
                json.dump({
                    'attendance_records': self.attendance_records,
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
        except Exception as e:
            print(f"⚠️ Error saving attendance records: {e}")
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """
        Execute a database query (simulated)
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Query results
        """
        # Simulate query execution
        # In real implementation, use MySQL connector
        return []
    
    def get_database_stats(self) -> Dict:
        """Get database statistics"""
        return {
            'total_students': len(self.students),
            'total_courses': len(self.courses),
            'total_attendance_records': len(self.attendance_records),
            'database_status': 'connected',
            'last_updated': datetime.now().isoformat()
        }


# Initialize global database connection
db_connection = DatabaseConnection()


def get_db_connection():
    """Get the global database connection instance"""
    return db_connection


if __name__ == "__main__":
    print("🗄️ Testing Database Module...")
    
    db = get_db_connection()
    stats = db.get_database_stats()
    print(f"\n📊 Database Stats:")
    print(json.dumps(stats, indent=2))
    
    # Test marking attendance
    attendance_data = {
        'student_id': 'STU10001',
        'course_id': 'CS101',
        'verification_method': 'face',
        'confidence_score': 0.94
    }
    result = db.mark_attendance(attendance_data)
    print(f"\n✅ Attendance Marking Test: {result['success']}")
