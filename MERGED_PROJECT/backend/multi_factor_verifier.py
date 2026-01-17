"""
Multi-Factor Verification System
Multi-Factor Attendance System - Team Chaos

Integrates ID Card, Fingerprint, and Face Recognition validation
with anomaly detection for comprehensive attendance verification.
"""

import json
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict

# Import individual validators
from IDcard.id_card_validator import IDCardValidator
from fingerprint_auth.fingerprint_validator import FingerprintValidator
from student_database import STUDENT_DATABASE


class MultiFactorVerifier:
    """
    Comprehensive multi-factor attendance verification system.
    
    Verification Factors (in order):
    1. ID Card (QR) - Validates physical ID card
    2. Face Recognition - Identifies student via facial features
    3. Fingerprint - Biometric fingerprint match with quality check
    
    Anomaly Detection:
    - Identity mismatch across factors
    - Biometric failures
    - Spoof/liveness failures
    - Account status issues
    """
    
    def __init__(self):
        self.id_validator = IDCardValidator()
        self.fingerprint_validator = FingerprintValidator()
        self.verification_logs = []
        self.stats = defaultdict(int)
    
    def verify_attendance(
        self,
        face_id: str,
        qr_id: str,
        fingerprint_id: str,
        device_id: str = "D1",
        fingerprint_quality: str = "good",
        liveness_check: bool = True,
        enforce_qr_lock: bool = True  # NEW: Enforce QR-based student locking
    ) -> Dict:
        """
        Perform complete multi-factor attendance verification.
        
        ENHANCED SECURITY: When enforce_qr_lock=True, face_id and fingerprint_id
        MUST match qr_id. This prevents someone from scanning another person's
        QR code and using their own biometrics.
        
        Args:
            face_id: Student ID detected from face recognition
            qr_id: Student ID from QR code scan (REFERENCE ID)
            fingerprint_id: Student ID for fingerprint lookup
            device_id: Device performing verification
            fingerprint_quality: "good" or "poor"
            liveness_check: Whether liveness detection passes
            enforce_qr_lock: If True, enforces that all IDs match qr_id
        
        Returns:
            Complete verification results with all factors
        """
        self.stats['total_verifications'] += 1
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "device_id": device_id,
            "factors": {
                "face_id": face_id,
                "qr_id": qr_id,
                "fingerprint_id": fingerprint_id
            },
            "validations": {},
            "anomalies": [],
            "risk_score": 0,
            "final_decision": "DENIED",
            "reason": "",
            "security_mode": "QR_LOCKED" if enforce_qr_lock else "OPEN"
        }
        
        # CRITICAL SECURITY CHECK: Enforce QR-based locking
        if enforce_qr_lock:
            # Check if face ID matches QR ID
            if face_id != qr_id:
                result["anomalies"].append("face_qr_mismatch")
                result["risk_score"] += 100  # Critical security violation
                result["final_decision"] = "DENIED"
                result["reason"] = f"SECURITY VIOLATION: Face ID ({face_id}) does not match QR Code ID ({qr_id}). Cannot use another person's QR code!"
                self.stats['failed_verifications'] += 1
                self.verification_logs.append(result)
                return result
            
            # Check if fingerprint ID matches QR ID
            if fingerprint_id != qr_id:
                result["anomalies"].append("fingerprint_qr_mismatch")
                result["risk_score"] += 100  # Critical security violation
                result["final_decision"] = "DENIED"
                result["reason"] = f"SECURITY VIOLATION: Fingerprint ID ({fingerprint_id}) does not match QR Code ID ({qr_id}). Cannot use another person's QR code!"
                self.stats['failed_verifications'] += 1
                self.verification_logs.append(result)
                return result
        
        # Step 1: ID Card Validation (First Factor)
        id_result = self.id_validator.verify_id_card(qr_id, device_id)
        result["validations"]["id_card"] = id_result
        
        if id_result["status"] != "SUCCESS":
            result["anomalies"].append("id_card_invalid")
            result["risk_score"] += 30
        
        # Step 2: Face Recognition Check (Second Factor)
        # Must match QR ID when locked
        face_result = self._validate_face_recognition(face_id, expected_id=qr_id if enforce_qr_lock else None)
        result["validations"]["face_recognition"] = face_result
        
        if not face_result["valid"]:
            result["anomalies"].append("face_recognition_failed")
            result["risk_score"] += 30
        
        # Step 3: Fingerprint Validation (Third Factor)
        # Must match QR ID when locked
        fingerprint_good_scan = (fingerprint_quality == "good")
        fingerprint_result = self.fingerprint_validator.verify_fingerprint(
            student_id=fingerprint_id,
            is_good_scan=fingerprint_good_scan,
            is_live=liveness_check,
            expected_id=qr_id if enforce_qr_lock else None
        )
        result["validations"]["fingerprint"] = fingerprint_result
        
        if fingerprint_result["final_result"] != "VERIFIED":
            result["anomalies"].append("fingerprint_failed")
            result["risk_score"] += 30
        
        # Step 4: Cross-Factor Identity Verification (only if not using QR lock)
        if not enforce_qr_lock:
            identity_check = self._check_identity_consistency(face_id, qr_id, fingerprint_id)
            result["identity_check"] = identity_check
            
            if not identity_check["consistent"]:
                result["anomalies"].append("identity_mismatch")
                result["risk_score"] += 40
                result["reason"] = identity_check["reason"]
        else:
            # In QR lock mode, identity is guaranteed to match
            result["identity_check"] = {
                "consistent": True,
                "reason": "All factors locked to QR code student ID",
                "matched_id": qr_id
            }
        
        # Step 5: Account Status Check
        student_id = qr_id  # Use QR ID as the authoritative student ID
        if student_id in STUDENT_DATABASE:
            student = STUDENT_DATABASE[student_id]
            result["student_info"] = {
                "id": student_id,
                "name": student["name"],
                "department": student.get("department", "N/A"),
                "year": student.get("year", "N/A"),
                "status": student["status"]
            }
            
            if student["status"] != "active":
                result["anomalies"].append("account_suspended")
                result["risk_score"] += 50
        
        # Final Decision Logic
        result["final_decision"], result["reason"] = self._make_final_decision(result)
        
        # Update statistics
        if result["final_decision"] == "APPROVED":
            self.stats['successful_verifications'] += 1
        else:
            self.stats['failed_verifications'] += 1
        
        # Log verification
        self.verification_logs.append(result)
        
        return result
    
    def _validate_face_recognition(self, face_id: str, expected_id: Optional[str] = None) -> Dict:
        """
        Validate face recognition result.
        
        Args:
            face_id: Detected student ID from facial recognition
            expected_id: If provided, face_id MUST match this ID
        
        Returns:
            Validation result dictionary
        """
        # SECURITY: Check if face ID matches expected ID (from QR code)
        if expected_id and face_id != expected_id:
            return {
                "valid": False,
                "reason": f"Face ID mismatch: Expected {expected_id}, but detected {face_id}",
                "confidence": 0,
                "security_violation": True
            }
        
        if not face_id or face_id == "unknown":
            return {
                "valid": False,
                "reason": "Face not recognized",
                "confidence": 0
            }
        
        if face_id not in STUDENT_DATABASE:
            return {
                "valid": False,
                "reason": "Face ID not in database",
                "confidence": 50
            }
        
        # Simulate confidence score
        import hashlib
        hash_val = int(hashlib.md5(face_id.encode()).hexdigest()[:8], 16)
        confidence = 85 + (hash_val % 15)
        
        return {
            "valid": True,
            "reason": "Face recognized successfully",
            "confidence": confidence,
            "student": STUDENT_DATABASE[face_id]["name"]
        }
    
    def _check_identity_consistency(self, face_id: str, qr_id: str, fingerprint_id: str) -> Dict:
        """Check if all three identity factors match."""
        ids = [face_id, qr_id, fingerprint_id]
        
        # Check if all IDs are the same
        if len(set(ids)) == 1:
            return {
                "consistent": True,
                "reason": "All identity factors match",
                "matched_id": face_id
            }
        
        # Identify mismatches
        mismatches = []
        if qr_id != face_id:
            mismatches.append(f"ID Card ({qr_id}) ≠ Face ({face_id})")
        if qr_id != fingerprint_id:
            mismatches.append(f"ID Card ({qr_id}) ≠ Fingerprint ({fingerprint_id})")
        if face_id != fingerprint_id:
            mismatches.append(f"Face ({face_id}) ≠ Fingerprint ({fingerprint_id})")
        
        return {
            "consistent": False,
            "reason": "Identity mismatch: " + "; ".join(mismatches),
            "face_id": face_id,
            "qr_id": qr_id,
            "fingerprint_id": fingerprint_id
        }
    
    def _make_final_decision(self, result: Dict) -> tuple:
        """Make final attendance decision based on all factors."""
        # Critical failures
        if "identity_mismatch" in result["anomalies"]:
            return "DENIED", "Identity mismatch detected - Possible impersonation attempt"
        
        if "account_suspended" in result["anomalies"]:
            return "DENIED", "Student account is suspended - Attendance not allowed"
        
        # Check if all three factors passed
        face_valid = result["validations"]["face_recognition"]["valid"]
        id_valid = result["validations"]["id_card"]["status"] == "SUCCESS"
        fingerprint_valid = result["validations"]["fingerprint"]["final_result"] == "VERIFIED"
        
        if face_valid and id_valid and fingerprint_valid:
            if result["risk_score"] == 0:
                return "APPROVED", "All verification factors passed - Attendance approved"
            else:
                return "APPROVED_WITH_WARNING", f"Attendance approved but with risk score: {result['risk_score']}"
        
        # Partial failures
        failed_factors = []
        if not face_valid:
            failed_factors.append("Face Recognition")
        if not id_valid:
            failed_factors.append("ID Card")
        if not fingerprint_valid:
            failed_factors.append("Fingerprint")
        
        return "DENIED", f"Failed verification factors: {', '.join(failed_factors)}"
    
    def batch_verify(self, verification_requests: List[Dict]) -> List[Dict]:
        """
        Process multiple attendance verifications in batch.
        
        Args:
            verification_requests: List of verification request dicts
        
        Returns:
            List of verification results
        """
        results = []
        
        print(f"\n🔍 Starting batch verification of {len(verification_requests)} attendance records...")
        
        for i, req in enumerate(verification_requests, 1):
            print(f"\n[{i}/{len(verification_requests)}] Verifying: {req.get('face_id', 'Unknown')}")
            
            result = self.verify_attendance(
                face_id=req.get('face_id'),
                qr_id=req.get('qr_id'),
                fingerprint_id=req.get('fingerprint_id'),
                device_id=req.get('device_id', 'D1'),
                fingerprint_quality=req.get('fingerprint_quality', 'good'),
                liveness_check=req.get('liveness_check', True)
            )
            
            results.append(result)
            
            # Print summary
            status_icon = "✅" if result["final_decision"] == "APPROVED" else "❌"
            print(f"  {status_icon} {result['final_decision']}: {result['reason']}")
        
        return results
    
    def get_statistics(self) -> Dict:
        """Get verification statistics."""
        return {
            "total_verifications": self.stats['total_verifications'],
            "successful": self.stats['successful_verifications'],
            "failed": self.stats['failed_verifications'],
            "success_rate": f"{(self.stats['successful_verifications'] / max(self.stats['total_verifications'], 1)) * 100:.1f}%"
        }
    
    def generate_report(self) -> Dict:
        """Generate comprehensive verification report."""
        anomaly_counts = defaultdict(int)
        risk_distribution = {"low": 0, "medium": 0, "high": 0}
        
        for log in self.verification_logs:
            # Count anomalies
            for anomaly in log["anomalies"]:
                anomaly_counts[anomaly] += 1
            
            # Risk distribution
            risk = log["risk_score"]
            if risk == 0:
                risk_distribution["low"] += 1
            elif risk <= 50:
                risk_distribution["medium"] += 1
            else:
                risk_distribution["high"] += 1
        
        return {
            "statistics": self.get_statistics(),
            "anomaly_counts": dict(anomaly_counts),
            "risk_distribution": risk_distribution,
            "total_logs": len(self.verification_logs)
        }


def main():
    """Demonstration of multi-factor verification system."""
    print("\n" + "="*80)
    print("  MULTI-FACTOR ATTENDANCE VERIFICATION SYSTEM")
    print("  Team Chaos - Comprehensive Authentication Demo")
    print("="*80 + "\n")
    
    verifier = MultiFactorVerifier()
    
    # Test Case 1: Perfect Match - All Factors Pass
    print("TEST 1: Perfect Verification (All Factors Match)")
    print("-" * 80)
    result = verifier.verify_attendance(
        face_id="A101",
        qr_id="A101",
        fingerprint_id="A101",
        device_id="D1"
    )
    print(f"Decision: {result['final_decision']}")
    print(f"Reason: {result['reason']}")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Anomalies: {result['anomalies'] if result['anomalies'] else 'None'}")
    print()
    
    # Test Case 2: Identity Mismatch
    print("TEST 2: Identity Mismatch (Face ≠ ID Card)")
    print("-" * 80)
    result = verifier.verify_attendance(
        face_id="A101",
        qr_id="A102",
        fingerprint_id="A101",
        device_id="D1"
    )
    print(f"Decision: {result['final_decision']}")
    print(f"Reason: {result['reason']}")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Anomalies: {result['anomalies']}")
    print()
    
    # Test Case 3: Suspended Account
    print("TEST 3: Suspended Student (A108)")
    print("-" * 80)
    result = verifier.verify_attendance(
        face_id="A108",
        qr_id="A108",
        fingerprint_id="A108",
        device_id="D1"
    )
    print(f"Decision: {result['final_decision']}")
    print(f"Reason: {result['reason']}")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Anomalies: {result['anomalies']}")
    print()
    
    # Test Case 4: Poor Fingerprint Quality
    print("TEST 4: Poor Fingerprint Quality")
    print("-" * 80)
    result = verifier.verify_attendance(
        face_id="A105",
        qr_id="A105",
        fingerprint_id="A105",
        device_id="D1",
        fingerprint_quality="poor"
    )
    print(f"Decision: {result['final_decision']}")
    print(f"Reason: {result['reason']}")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Anomalies: {result['anomalies']}")
    print()
    
    # Test Case 5: Spoof Attempt (Fake Fingerprint)
    print("TEST 5: Liveness Check Failed (Fake Fingerprint)")
    print("-" * 80)
    result = verifier.verify_attendance(
        face_id="A110",
        qr_id="A110",
        fingerprint_id="A110",
        device_id="D1",
        liveness_check=False
    )
    print(f"Decision: {result['final_decision']}")
    print(f"Reason: {result['reason']}")
    print(f"Risk Score: {result['risk_score']}")
    print(f"Anomalies: {result['anomalies']}")
    print()
    
    # Statistics Summary
    print("="*80)
    print("VERIFICATION STATISTICS")
    print("="*80)
    stats = verifier.get_statistics()
    print(f"Total Verifications: {stats['total_verifications']}")
    print(f"Successful: {stats['successful']}")
    print(f"Failed: {stats['failed']}")
    print(f"Success Rate: {stats['success_rate']}")
    
    # Generate Report
    report = verifier.generate_report()
    print(f"\nAnomalies Detected:")
    for anomaly, count in report['anomaly_counts'].items():
        print(f"  - {anomaly.replace('_', ' ').title()}: {count}")
    
    print(f"\nRisk Distribution:")
    print(f"  - Low Risk (0): {report['risk_distribution']['low']}")
    print(f"  - Medium Risk (1-50): {report['risk_distribution']['medium']}")
    print(f"  - High Risk (>50): {report['risk_distribution']['high']}")
    
    print("\n" + "="*80)
    print("Testing complete!")
    print("="*80 + "\n")
    
    input("Press Enter to exit...")


if __name__ == "__main__":
    main()
