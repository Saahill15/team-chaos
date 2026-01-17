"""
TESS - Sample Test Data Generator
Person 5 - Analytics & Reporting Module
Generates realistic test data for development and testing
"""

import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any


class SampleDataGenerator:
    """Generate sample data for testing the analytics module"""
    
    def __init__(self):
        self.departments = ['Computer Science', 'Information Technology', 'Electronics', 'Mechanical']
        self.courses = [
            {'id': 'CS101', 'name': 'Introduction to Programming', 'dept': 'Computer Science'},
            {'id': 'CS202', 'name': 'Data Structures', 'dept': 'Computer Science'},
            {'id': 'CS303', 'name': 'Database Systems', 'dept': 'Computer Science'},
            {'id': 'IT101', 'name': 'Web Development', 'dept': 'Information Technology'},
            {'id': 'IT202', 'name': 'Network Security', 'dept': 'Information Technology'},
            {'id': 'MATH301', 'name': 'Linear Algebra', 'dept': 'Computer Science'},
            {'id': 'ENG101', 'name': 'Technical Writing', 'dept': 'Computer Science'}
        ]
        self.first_names = ['Aarav', 'Diya', 'Arjun', 'Ananya', 'Vihaan', 'Isha', 'Reyansh', 
                           'Aanya', 'Ayaan', 'Navya', 'Krishna', 'Sara', 'Advait', 'Myra']
        self.last_names = ['Sharma', 'Patel', 'Kumar', 'Singh', 'Reddy', 'Gupta', 'Joshi', 
                          'Nair', 'Malhotra', 'Chopra', 'Verma', 'Agarwal']
        self.verification_methods = ['Facial Recognition', 'Fingerprint', 'ID Card', 'Multi-Factor']
    
    def generate_students(self, count: int = 50) -> List[Dict[str, Any]]:
        """Generate sample student data"""
        students = []
        
        for i in range(count):
            student_id = f"STU{10000 + i}"
            student = {
                'student_id': student_id,
                'name': f"{random.choice(self.first_names)} {random.choice(self.last_names)}",
                'email': f"{student_id.lower()}@university.edu",
                'department': random.choice(self.departments),
                'year': random.randint(1, 4),
                'enrolled_courses': random.sample([c['id'] for c in self.courses], k=random.randint(4, 6))
            }
            students.append(student)
        
        return students
    
    def generate_attendance_records(self, students: List[Dict], days: int = 60) -> List[Dict[str, Any]]:
        """Generate sample attendance records"""
        records = []
        end_date = datetime.now()
        
        for student in students:
            # Assign attendance pattern (good, average, poor, irregular)
            pattern = random.choices(
                ['good', 'average', 'poor', 'irregular'],
                weights=[0.4, 0.35, 0.15, 0.1]
            )[0]
            
            attendance_probability = {
                'good': 0.92,
                'average': 0.80,
                'poor': 0.60,
                'irregular': 0.75
            }[pattern]
            
            for day in range(days):
                current_date = end_date - timedelta(days=day)
                
                # Skip weekends
                if current_date.weekday() >= 5:
                    continue
                
                # Each student has 2-3 classes per day
                for course_id in random.sample(student['enrolled_courses'], k=random.randint(1, 3)):
                    # Determine if student attended
                    attended = random.random() < attendance_probability
                    
                    if attended:
                        # Determine if late
                        is_late = random.random() < 0.15
                        status = 'Late' if is_late else 'Present'
                        
                        # Random time between 8 AM and 5 PM
                        hour = random.randint(8, 16)
                        minute = random.randint(0, 59)
                        
                        # Lower confidence for potential proxy attempts
                        confidence = random.uniform(0.85, 0.99)
                        if pattern == 'irregular' and random.random() < 0.05:
                            confidence = random.uniform(0.55, 0.75)  # Suspicious
                        
                        record = {
                            'record_id': f"REC{len(records) + 1:06d}",
                            'student_id': student['student_id'],
                            'course_id': course_id,
                            'date': current_date.strftime('%Y-%m-%d'),
                            'time': f"{hour:02d}:{minute:02d}",
                            'timestamp': current_date.replace(hour=hour, minute=minute).isoformat(),
                            'status': status,
                            'verification_method': random.choice(self.verification_methods),
                            'confidence_score': round(confidence, 2)
                        }
                    else:
                        record = {
                            'record_id': f"REC{len(records) + 1:06d}",
                            'student_id': student['student_id'],
                            'course_id': course_id,
                            'date': current_date.strftime('%Y-%m-%d'),
                            'time': None,
                            'timestamp': None,
                            'status': 'Absent',
                            'verification_method': None,
                            'confidence_score': None
                        }
                    
                    records.append(record)
        
        return records
    
    def generate_anomalies(self, attendance_records: List[Dict]) -> List[Dict[str, Any]]:
        """Generate sample anomaly data based on attendance patterns"""
        anomalies = []
        
        # Find low confidence records (potential proxy)
        low_confidence_records = [r for r in attendance_records 
                                 if r.get('confidence_score') and r['confidence_score'] < 0.75]
        
        for record in low_confidence_records[:10]:  # Top 10 suspicious
            anomalies.append({
                'anomaly_id': f"ANO{len(anomalies) + 1:04d}",
                'type': 'proxy_attempt',
                'severity': 'critical',
                'student_id': record['student_id'],
                'course_id': record['course_id'],
                'date': record['date'],
                'description': f"Low facial recognition confidence ({record['confidence_score']})",
                'detected_at': datetime.now().isoformat(),
                'status': 'pending_review'
            })
        
        # Simulate sudden attendance drops
        for i in range(5):
            anomalies.append({
                'anomaly_id': f"ANO{len(anomalies) + 1:04d}",
                'type': 'sudden_drop',
                'severity': 'warning',
                'student_id': f"STU{10000 + random.randint(0, 49)}",
                'description': f"Attendance dropped from {random.randint(85, 95)}% to {random.randint(55, 70)}% in 2 weeks",
                'detected_at': (datetime.now() - timedelta(hours=random.randint(1, 48))).isoformat(),
                'status': 'detected'
            })
        
        # Simulate late arrival patterns
        for i in range(8):
            anomalies.append({
                'anomaly_id': f"ANO{len(anomalies) + 1:04d}",
                'type': 'late_pattern',
                'severity': 'info',
                'student_id': f"STU{10000 + random.randint(0, 49)}",
                'description': f"Late for {random.randint(5, 10)} consecutive sessions",
                'detected_at': (datetime.now() - timedelta(days=random.randint(1, 7))).isoformat(),
                'status': 'detected'
            })
        
        return anomalies
    
    def calculate_student_statistics(self, student_id: str, records: List[Dict]) -> Dict[str, Any]:
        """Calculate statistics for a specific student"""
        student_records = [r for r in records if r['student_id'] == student_id]
        
        total_records = len(student_records)
        present = len([r for r in student_records if r['status'] in ['Present', 'Late']])
        absent = len([r for r in student_records if r['status'] == 'Absent'])
        late = len([r for r in student_records if r['status'] == 'Late'])
        
        attendance_percentage = (present / total_records * 100) if total_records > 0 else 0
        
        # Course-wise breakdown
        courses = {}
        for record in student_records:
            course = record['course_id']
            if course not in courses:
                courses[course] = {'total': 0, 'present': 0, 'absent': 0}
            
            courses[course]['total'] += 1
            if record['status'] in ['Present', 'Late']:
                courses[course]['present'] += 1
            else:
                courses[course]['absent'] += 1
        
        # Calculate percentages
        for course in courses:
            total = courses[course]['total']
            courses[course]['percentage'] = (courses[course]['present'] / total * 100) if total > 0 else 0
        
        return {
            'student_id': student_id,
            'total_classes': total_records,
            'present': present,
            'absent': absent,
            'late': late,
            'attendance_percentage': round(attendance_percentage, 2),
            'courses': courses
        }
    
    def save_to_file(self, data: Any, filename: str):
        """Save generated data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved {filename}")


def generate_all_sample_data():
    """Generate and save all sample data"""
    print("🔄 Generating sample data for TESS Analytics Module...\n")
    
    generator = SampleDataGenerator()
    
    # Generate students
    print("👥 Generating students...")
    students = generator.generate_students(50)
    generator.save_to_file(students, 'sample_students.json')
    
    # Generate attendance records
    print("📋 Generating attendance records...")
    attendance_records = generator.generate_attendance_records(students, days=60)
    generator.save_to_file(attendance_records, 'sample_attendance.json')
    
    # Generate anomalies
    print("🚨 Generating anomalies...")
    anomalies = generator.generate_anomalies(attendance_records)
    generator.save_to_file(anomalies, 'sample_anomalies.json')
    
    # Generate statistics for first 5 students
    print("📊 Generating statistics...")
    statistics = []
    for student in students[:5]:
        stats = generator.calculate_student_statistics(student['student_id'], attendance_records)
        statistics.append(stats)
    generator.save_to_file(statistics, 'sample_statistics.json')
    
    # Generate summary
    summary = {
        'generated_at': datetime.now().isoformat(),
        'total_students': len(students),
        'total_courses': len(generator.courses),
        'total_attendance_records': len(attendance_records),
        'total_anomalies': len(anomalies),
        'date_range': {
            'start': (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d'),
            'end': datetime.now().strftime('%Y-%m-%d')
        },
        'statistics': {
            'avg_attendance': round(sum(s['attendance_percentage'] for s in statistics) / len(statistics), 2),
            'students_below_threshold': len([s for s in statistics if s['attendance_percentage'] < 75]),
            'critical_anomalies': len([a for a in anomalies if a['severity'] == 'critical'])
        }
    }
    generator.save_to_file(summary, 'sample_summary.json')
    
    print(f"""
    ✨ Sample data generation complete!
    
    📊 Summary:
    - Students: {len(students)}
    - Courses: {len(generator.courses)}
    - Attendance Records: {len(attendance_records)}
    - Anomalies: {len(anomalies)}
    - Average Attendance: {summary['statistics']['avg_attendance']}%
    - At-Risk Students: {summary['statistics']['students_below_threshold']}
    - Critical Anomalies: {summary['statistics']['critical_anomalies']}
    
    📁 Generated files:
    - sample_students.json
    - sample_attendance.json
    - sample_anomalies.json
    - sample_statistics.json
    - sample_summary.json
    """)


if __name__ == '__main__':
    generate_all_sample_data()
