"""
Unified Student Database
Multi-Factor Attendance System - Team Chaos

Centralized student data for ID card and fingerprint validation.
Single source of truth for all authentication modules.
"""

# Unified Student Database
# Contains all student information for ID card and fingerprint validation
STUDENT_DATABASE = {
    "A101": {
        "name": "Alice Johnson",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a101f1234567890abcdef",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-15"
    },
    "A102": {
        "name": "Bob Smith",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a102f2345678901bcdef0",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-16"
    },
    "A103": {
        "name": "Charlie Brown",
        "department": "ECE",
        "year": 2,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a103f3456789012cdef01",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-17"
    },
    "A104": {
        "name": "Diana Prince",
        "department": "CSE",
        "year": 4,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a104f4567890123def012",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-18"
    },
    "A105": {
        "name": "Eve Taylor",
        "department": "ME",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a105f5678901234ef0123",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-19"
    },
    "A106": {
        "name": "Frank Miller",
        "department": "CSE",
        "year": 2,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a106f6789012345f01234",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-20"
    },
    "A107": {
        "name": "Grace Lee",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a107f7890123456012345",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-21"
    },
    "A108": {
        "name": "Henry Davis",
        "department": "IT",
        "year": 4,
        "status": "suspended",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a108f8901234567123456",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-22"
    },
    "A109": {
        "name": "Ivy Chen",
        "department": "CSE",
        "year": 2,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a109f9012345678234567",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-23"
    },
    "A110": {
        "name": "Jack Wilson",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a110f0123456789345678",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-24"
    },
    "A111": {
        "name": "Kate Moore",
        "department": "ECE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a111f1234567890456789",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-25"
    },
    "A112": {
        "name": "Leo Anderson",
        "department": "CSE",
        "year": 4,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a112f2345678901567890",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-26"
    },
    "A113": {
        "name": "Maya Patel",
        "department": "CSE",
        "year": 2,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a113f3456789012678901",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-27"
    },
    "A114": {
        "name": "Noah White",
        "department": "ME",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a114f4567890123789012",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-28"
    },
    "A115": {
        "name": "Olivia Black",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a115f5678901234890123",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-29"
    },
    "A116": {
        "name": "Paul Green",
        "department": "IT",
        "year": 2,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a116f6789012345901234",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-30"
    },
    "A117": {
        "name": "Quinn Harris",
        "department": "CSE",
        "year": 4,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a117f7890123456012345",
        "quality_threshold": 70,
        "enrolled_date": "2024-01-31"
    },
    "A118": {
        "name": "Rachel King",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a118f8901234567123456",
        "quality_threshold": 70,
        "enrolled_date": "2024-02-01"
    },
    "A119": {
        "name": "Sam Turner",
        "department": "ECE",
        "year": 2,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a119f9012345678234567",
        "quality_threshold": 70,
        "enrolled_date": "2024-02-02"
    },
    "A120": {
        "name": "Tina Scott",
        "department": "CSE",
        "year": 3,
        "status": "active",
        "id_card_enrolled": True,
        "fingerprint_enrolled": True,
        "fingerprint_template": "a120f0123456789345678",
        "quality_threshold": 70,
        "enrolled_date": "2024-02-03"
    }
}


def get_student(student_id: str) -> dict:
    """Get student information by ID."""
    return STUDENT_DATABASE.get(student_id)


def get_all_students() -> dict:
    """Get all students in the database."""
    return STUDENT_DATABASE


def get_active_students() -> dict:
    """Get only active students."""
    return {k: v for k, v in STUDENT_DATABASE.items() if v['status'] == 'active'}


def get_suspended_students() -> dict:
    """Get only suspended students."""
    return {k: v for k, v in STUDENT_DATABASE.items() if v['status'] == 'suspended'}


def is_student_enrolled(student_id: str) -> bool:
    """Check if student exists in database."""
    return student_id in STUDENT_DATABASE


def get_student_count() -> dict:
    """Get count statistics."""
    total = len(STUDENT_DATABASE)
    active = len(get_active_students())
    suspended = len(get_suspended_students())
    
    return {
        "total": total,
        "active": active,
        "suspended": suspended
    }
