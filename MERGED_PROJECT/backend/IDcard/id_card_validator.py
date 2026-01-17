"""
ID Card Validation Module
Multi-Factor Attendance System - Person 3
Simulates QR code ID card scanning and validation
"""

import json
import random
from datetime import datetime
from typing import Dict, List, Optional
from student_database import STUDENT_DATABASE


class IDCardValidator:
    """Simulates ID card validation for attendance system"""
    
    def __init__(self, database: Dict = None):
        """Initialize validator with student database"""
        self.database = database or STUDENT_DATABASE
        self.validation_logs = []
    
    def scan_qr_code(self, qr_data: str) -> Dict:
        """
        Simulate QR code scanning from student ID card
        
        Args:
            qr_data: QR code data (student ID)
            
        Returns:
            Dict with scan results
        """
        print(f"📱 Scanning QR code: {qr_data}")
        
        # Simulate scanning delay
        scan_result = {
            "qr_id": qr_data,
            "scan_time": datetime.now().isoformat(),
            "readable": True,
            "quality": random.choice(["excellent", "good", "fair"])
        }
        
        return scan_result
    
    def validate_student_id(self, student_id: str) -> Dict:
        """
        Validate student ID against database
        
        Args:
            student_id: Student ID to validate
            
        Returns:
            Dict with validation results
        """
        # Check if ID exists in database
        if student_id not in self.database:
            return {
                "valid": False,
                "reason": "ID not found in database",
                "student_id": student_id
            }
        
        # Get student info
        student_info = self.database[student_id]
        
        # Check student status
        if student_info["status"] != "active":
            return {
                "valid": False,
                "reason": f"Student status: {student_info['status']}",
                "student_id": student_id,
                "student_info": student_info
            }
        
        # Valid student
        return {
            "valid": True,
            "student_id": student_id,
            "student_info": student_info
        }
    
    def check_card_format(self, qr_data: str) -> Dict:
        """
        Validate QR code format
        
        Args:
            qr_data: QR code data to validate
            
        Returns:
            Dict with format validation results
        """
        # Check format (expected: A followed by 3 digits, or any valid student ID format)
        if not qr_data:
            return {"valid": False, "reason": "Empty QR code"}
        
        # Allow flexible ID format - just check it's not empty and has reasonable length
        if len(qr_data) < 3 or len(qr_data) > 20:
            return {"valid": False, "reason": "Invalid ID length"}
        
        # Accept IDs starting with A or any alphanumeric format
        if not (qr_data[0].isalpha() or qr_data[0].isdigit()):
            return {"valid": False, "reason": "Invalid ID prefix"}
        
        if not qr_data[1:].isdigit():
            return {"valid": False, "reason": "Invalid ID format"}
        
        return {"valid": True}
    
    def verify_id_card(self, qr_data: str, device_id: str = "D1") -> Dict:
        """
        Complete ID card verification workflow
        
        Args:
            qr_data: QR code data from card
            device_id: Device performing the scan
            
        Returns:
            Dict with complete verification results
        """
        verification = {
            "timestamp": datetime.now().isoformat(),
            "device_id": device_id,
            "qr_data": qr_data,
            "steps": []
        }
        
        # Step 1: Scan QR code
        scan_result = self.scan_qr_code(qr_data)
        verification["steps"].append({"step": "scan", "result": scan_result})
        
        if not scan_result["readable"]:
            verification["status"] = "FAILED"
            verification["reason"] = "QR code not readable"
            return verification
        
        # Step 2: Check format
        format_check = self.check_card_format(qr_data)
        verification["steps"].append({"step": "format_check", "result": format_check})
        
        if not format_check["valid"]:
            verification["status"] = "FAILED"
            verification["reason"] = format_check["reason"]
            return verification
        
        # Step 3: Validate against database
        validation = self.validate_student_id(qr_data)
        verification["steps"].append({"step": "database_validation", "result": validation})
        
        if not validation["valid"]:
            verification["status"] = "FAILED"
            verification["reason"] = validation["reason"]
            return verification
        
        # All checks passed
        verification["status"] = "SUCCESS"
        verification["student_id"] = qr_data
        verification["student_info"] = validation["student_info"]
        
        # Log the verification
        self.validation_logs.append(verification)
        
        return verification
    
    def batch_verify(self, qr_codes: List[str], device_id: str = "D1") -> List[Dict]:
        """
        Verify multiple ID cards in batch
        
        Args:
            qr_codes: List of QR codes to verify
            device_id: Device performing verification
            
        Returns:
            List of verification results
        """
        results = []
        
        print(f"\n🔍 Starting batch verification of {len(qr_codes)} ID cards...")
        print(f"📱 Device: {device_id}\n")
        
        for i, qr_code in enumerate(qr_codes, 1):
            print(f"[{i}/{len(qr_codes)}] Verifying: {qr_code}")
            result = self.verify_id_card(qr_code, device_id)
            results.append(result)
            
            if result["status"] == "SUCCESS":
                print(f"    ✅ Valid - {result['student_info']['name']}")
            else:
                print(f"    ❌ Failed - {result['reason']}")
        
        return results
    
    def get_validation_summary(self) -> Dict:
        """Get summary of all validations performed"""
        total = len(self.validation_logs)
        successful = sum(1 for log in self.validation_logs if log["status"] == "SUCCESS")
        failed = total - successful
        
        return {
            "total_validations": total,
            "successful": successful,
            "failed": failed,
            "success_rate": f"{(successful/total*100):.1f}%" if total > 0 else "0%"
        }
    
    def save_logs(self, filename: str = "id_card_validation_logs.json"):
        """Save validation logs to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.validation_logs, f, indent=2)
        print(f"\n💾 Validation logs saved to {filename}")


def demo_id_card_validation():
    """Demo function to show ID card validation in action"""
    print("=" * 60)
    print("🎓 ID CARD VALIDATION SYSTEM - DEMO")
    print("=" * 60)
    
    # Initialize validator
    validator = IDCardValidator()
    
    # Test cases
    test_qr_codes = [
        "A101",  # Valid
        "A102",  # Valid
        "A108",  # Suspended student
        "A999",  # Not in database
        "B101",  # Invalid format
        "A1",    # Invalid length
    ]
    
    # Run batch verification
    results = validator.batch_verify(test_qr_codes, device_id="D1")
    
    # Display summary
    print("\n" + "=" * 60)
    print("📊 VALIDATION SUMMARY")
    print("=" * 60)
    summary = validator.get_validation_summary()
    for key, value in summary.items():
        print(f"   {key.replace('_', ' ').title()}: {value}")
    
    # Save logs
    validator.save_logs()
    
    return results


if __name__ == "__main__":
    demo_id_card_validation()
    
    # Keep window open for viewing results
    print("\n" + "="*60)
    input("Press ENTER to exit...")
