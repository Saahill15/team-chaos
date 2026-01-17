"""
Fingerprint Biometric Validator
Multi-Factor Attendance System - Team Chaos

This module simulates fingerprint biometric authentication for attendance verification.
It performs quality checks, template matching, and liveness detection.
"""

import json
import hashlib
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
from student_database import STUDENT_DATABASE


class FingerprintValidator:
    """
    Validates fingerprint biometric data for attendance verification.
    
    Validation Steps:
    1. Quality Check - Ensure fingerprint image quality is sufficient
    2. Template Extraction - Extract biometric features
    3. Database Matching - Match against enrolled templates
    4. Liveness Detection - Verify it's a real finger, not spoof
    """
    
    def __init__(self):
        self.stats = defaultdict(int)
        self.verification_log = []
    
    def simulate_quality_score(self, student_id: str, is_good_scan: bool = True) -> int:
        """
        Simulate fingerprint quality score (0-100).
        In real system, this would use image processing algorithms.
        """
        if not is_good_scan:
            return 45  # Poor quality
        
        # Simulate consistent quality for same student
        hash_val = int(hashlib.md5(student_id.encode()).hexdigest()[:8], 16)
        return 70 + (hash_val % 30)  # Range: 70-99
    
    def simulate_template_extraction(self, student_id: str, quality_score: int) -> Optional[str]:
        """
        Simulate biometric template extraction.
        Returns template hash if quality is sufficient.
        """
        if quality_score < 60:
            return None
        
        # Generate consistent template for same student
        template = f"{student_id.lower()}f{hashlib.md5(student_id.encode()).hexdigest()[:15]}"
        return template
    
    def simulate_liveness_check(self, is_live: bool = True) -> bool:
        """
        Simulate liveness detection (detects fake fingers, photos, silicone molds).
        In real system, this uses pulse detection, temperature sensing, etc.
        """
        return is_live
    
    def calculate_match_score(self, template1: str, template2: str) -> int:
        """
        Calculate similarity score between two fingerprint templates.
        Returns score 0-100.
        """
        if template1 == template2:
            return 95 + (int(hashlib.md5(template1.encode()).hexdigest()[:2], 16) % 5)
        
        # Check if templates are for different students
        if template1[:4] != template2[:4]:
            return 15 + (int(hashlib.md5(template1.encode()).hexdigest()[:2], 16) % 20)
        
        return 50  # Partial match
    
    def verify_fingerprint(
        self,
        student_id: str = None,
        fingerprint: str = None,
        is_good_scan: bool = True,
        is_live: bool = True,
        claimed_id: Optional[str] = None,
        expected_student_id: Optional[str] = None  # NEW: Lock to specific student
    ) -> Dict:
        """
        Perform complete fingerprint verification.
        
        ENHANCED SECURITY: When expected_student_id is provided, the verification
        will ONLY check against that specific student's fingerprint. This prevents
        unauthorized use of another person's QR code.
        
        Args:
            student_id: The actual student ID for fingerprint lookup
            fingerprint: Raw fingerprint data (for API compatibility)
            is_good_scan: Whether the scan quality is good
            is_live: Whether liveness check should pass
            claimed_id: The ID claimed by the person (for mismatch detection)
            expected_student_id: If provided, ONLY verify against this student's fingerprint
        
        Returns:
            Dictionary with verification results and details
        """
        self.stats['total_verifications'] += 1
        
        # Use expected_student_id if provided (QR-locked mode)
        if expected_student_id:
            student_id = expected_student_id
            claimed_id = expected_student_id
        
        if not student_id and fingerprint:
            # Extract student_id from fingerprint data if needed
            student_id = fingerprint
        
        result = {
            "student_id": student_id,
            "claimed_id": claimed_id or student_id,
            "expected_id": expected_student_id,
            "qr_locked": bool(expected_student_id),
            "timestamp": "2025-01-16T10:30:00Z",
            "steps": [],
            "final_result": "DENIED",
            "reason": "",
            "match_score": 0,
            "verified": False
        }
        
        # CRITICAL SECURITY CHECK: If expected_student_id provided, enforce strict matching
        if expected_student_id and student_id != expected_student_id:
            result["reason"] = f"SECURITY VIOLATION: Fingerprint verification locked to student {expected_student_id}, but attempting to verify {student_id}"
            result["security_violation"] = True
            result["steps"].append({
                "step": 0,
                "name": "QR Lock Validation",
                "status": "FAIL",
                "details": f"Expected student {expected_student_id}, got {student_id}"
            })
            self.stats['security_violations'] += 1
            self.verification_log.append(result)
            return result
        
        # Step 1: Quality Check
        quality_score = self.simulate_quality_score(student_id, is_good_scan)
        step1 = {
            "step": 1,
            "name": "Quality Check",
            "status": "PASS" if quality_score >= 60 else "FAIL",
            "details": f"Quality Score: {quality_score}/100 (minimum: 60)",
            "quality_score": quality_score
        }
        result["steps"].append(step1)
        
        if quality_score < 60:
            result["reason"] = "Poor fingerprint quality - Please clean finger and retry"
            self.stats['quality_failures'] += 1
            self.verification_log.append(result)
            return result
        
        # Step 2: Template Extraction
        scanned_template = self.simulate_template_extraction(student_id, quality_score)
        step2 = {
            "step": 2,
            "name": "Template Extraction",
            "status": "PASS" if scanned_template else "FAIL",
            "details": "Biometric features extracted" if scanned_template else "Failed to extract features"
        }
        result["steps"].append(step2)
        
        if not scanned_template:
            result["reason"] = "Cannot extract fingerprint features"
            self.stats['extraction_failures'] += 1
            self.verification_log.append(result)
            return result
        
        # Step 3: Database Matching (ONLY against expected student if QR-locked)
        claimed_id = claimed_id or student_id
        
        if claimed_id not in STUDENT_DATABASE or not STUDENT_DATABASE[claimed_id].get('fingerprint_enrolled', False):
            step3 = {
                "step": 3,
                "name": "Database Lookup",
                "status": "FAIL",
                "details": f"Student ID '{claimed_id}' not found in fingerprint database"
            }
            result["steps"].append(step3)
            result["reason"] = "Student not enrolled in biometric system"
            self.stats['not_enrolled'] += 1
            self.verification_log.append(result)
            return result
        
        enrolled_template = STUDENT_DATABASE[claimed_id]["fingerprint_template"]
        student_name = STUDENT_DATABASE[claimed_id]["name"]
        match_score = self.calculate_match_score(scanned_template, enrolled_template)
        result["match_score"] = match_score
        
        step3 = {
            "step": 3,
            "name": "Template Matching",
            "status": "PASS" if match_score >= 85 else "FAIL",
            "details": f"Match Score: {match_score}/100 (threshold: 85) - {student_name}",
            "match_score": match_score
        }
        result["steps"].append(step3)
        
        if match_score < 85:
            result["reason"] = "Fingerprint does not match enrolled template"
            if expected_student_id:
                result["reason"] += f" for student {expected_student_id}"
            self.stats['match_failures'] += 1
            self.verification_log.append(result)
            return result
        
        # Step 4: Liveness Detection
        liveness_passed = self.simulate_liveness_check(is_live)
        step4 = {
            "step": 4,
            "name": "Liveness Detection",
            "status": "PASS" if liveness_passed else "FAIL",
            "details": "Live finger detected" if liveness_passed else "Spoof attempt detected (fake finger)"
        }
        result["steps"].append(step4)
        
        if not liveness_passed:
            result["reason"] = "Liveness check failed - Possible spoof attempt"
            self.stats['liveness_failures'] += 1
            self.verification_log.append(result)
            return result
        
        # Step 5: Account Status Verification
        student_status = STUDENT_DATABASE[claimed_id]["status"]
        status_valid = student_status == "active"
        step5 = {
            "step": 5,
            "name": "Account Status Check",
            "status": "PASS" if status_valid else "FAIL",
            "details": f"Account Status: {student_status.upper()}" + ("" if status_valid else " - Attendance denied")
        }
        result["steps"].append(step5)
        
        if not status_valid:
            result["reason"] = f"Account is {student_status} - Attendance denied"
            result["student_name"] = student_name
            result["student_status"] = student_status
            self.stats['status_failures'] += 1
            self.verification_log.append(result)
            return result
        
        # All checks passed
        result["final_result"] = "VERIFIED"
        result["verified"] = True
        result["confidence"] = match_score / 100.0
        result["reason"] = f"Fingerprint successfully verified for {student_name} - Attendance allowed"
        result["student_name"] = student_name
        result["student_status"] = student_status
        result["student_department"] = STUDENT_DATABASE[claimed_id].get("department", "N/A")
        result["student_year"] = STUDENT_DATABASE[claimed_id].get("year", "N/A")
        self.stats['successful_verifications'] += 1
        self.verification_log.append(result)
        
        return result
    
    def batch_verify(self, verification_requests: List[Dict]) -> List[Dict]:
        """
        Verify multiple fingerprint scans in batch.
        
        Args:
            verification_requests: List of dicts with keys: student_id, is_good_scan, is_live, claimed_id
        
        Returns:
            List of verification results
        """
        results = []
        for req in verification_requests:
            result = self.verify_fingerprint(
                student_id=req.get('student_id'),
                is_good_scan=req.get('is_good_scan', True),
                is_live=req.get('is_live', True),
                claimed_id=req.get('claimed_id')
            )
            results.append(result)
        
        return results
    
    def get_validation_summary(self) -> Dict:
        """Get summary statistics of all validations performed."""
        return {
            "total_verifications": self.stats['total_verifications'],
            "successful": self.stats['successful_verifications'],
            "failed": self.stats['total_verifications'] - self.stats['successful_verifications'],
            "failure_reasons": {
                "quality_failures": self.stats['quality_failures'],
                "extraction_failures": self.stats['extraction_failures'],
                "not_enrolled": self.stats['not_enrolled'],
                "match_failures": self.stats['match_failures'],
                "liveness_failures": self.stats['liveness_failures'],
                "status_failures": self.stats['status_failures']
            }
        }
    
    def get_enrolled_students(self) -> List[Dict]:
        """Get list of all students enrolled in fingerprint system."""
        students = []
        for student_id, data in sorted(STUDENT_DATABASE.items()):
            if data.get('fingerprint_enrolled', False):
                students.append({
                    "student_id": student_id,
                    "name": data["name"],
                    "status": data["status"],
                    "enrolled_date": data["enrolled_date"]
                })
        return students


def main():
    """Demonstration of fingerprint validator."""
    print("\n" + "="*70)
    print("  FINGERPRINT BIOMETRIC VALIDATOR")
    print("  Multi-Factor Attendance System - Team Chaos")
    print("="*70 + "\n")
    
    validator = FingerprintValidator()
    
    # Test Case 1: Valid student with good scan
    print("TEST 1: Valid Student (A101) - Good Scan")
    print("-" * 70)
    result = validator.verify_fingerprint("A101")
    print(f"Result: {result['final_result']}")
    for step in result['steps']:
        print(f"  [{step['step']}/4] {step['name']}: {step['status']} - {step['details']}")
    print()
    
    # Test Case 2: Poor quality scan
    print("TEST 2: Valid Student (A102) - Poor Quality Scan")
    print("-" * 70)
    result = validator.verify_fingerprint("A102", is_good_scan=False)
    print(f"Result: {result['final_result']}")
    for step in result['steps']:
        print(f"  [{step['step']}/4] {step['name']}: {step['status']} - {step['details']}")
    print()
    
    # Test Case 3: Identity mismatch
    print("TEST 3: Identity Mismatch (A103 using A104's fingerprint)")
    print("-" * 70)
    result = validator.verify_fingerprint("A104", claimed_id="A103")
    print(f"Result: {result['final_result']}")
    for step in result['steps']:
        print(f"  [{step['step']}/4] {step['name']}: {step['status']} - {step['details']}")
    print()
    
    # Test Case 4: Spoof attempt
    print("TEST 4: Liveness Check Failure (Fake Finger)")
    print("-" * 70)
    result = validator.verify_fingerprint("A105", is_live=False)
    print(f"Result: {result['final_result']}")
    for step in result['steps']:
        print(f"  [{step['step']}/4] {step['name']}: {step['status']} - {step['details']}")
    print()
    
    # Test Case 5: Student not enrolled
    print("TEST 5: Student Not Enrolled (A999)")
    print("-" * 70)
    result = validator.verify_fingerprint("A999")
    print(f"Result: {result['final_result']}")
    for step in result['steps']:
        print(f"  [{step['step']}/4] {step['name']}: {step['status']} - {step['details']}")
    print()
    
    # Statistics
    print("="*70)
    print("VALIDATION STATISTICS")
    print("="*70)
    stats = validator.get_validation_summary()
    print(f"Total Verifications: {stats['total_verifications']}")
    print(f"Successful: {stats['successful']}")
    print(f"Failed: {stats['failed']}")
    print(f"\nFailure Breakdown:")
    for reason, count in stats['failure_reasons'].items():
        if count > 0:
            print(f"  - {reason.replace('_', ' ').title()}: {count}")
    
    print("\n" + "="*70)
    print("Testing complete!")
    print("="*70 + "\n")
    
    input("Press Enter to exit...")


if __name__ == "__main__":
    main()
