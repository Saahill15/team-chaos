"""
Comprehensive Test Cases for ID Card Validator
Demonstrates all validation scenarios
"""

from id_card_validator import IDCardValidator
import json


def print_test_header(test_name):
    """Print formatted test header"""
    print("\n" + "="*70)
    print(f"TEST: {test_name}")
    print("="*70)


def print_result(result):
    """Print formatted validation result"""
    status_symbol = "✅" if result["status"] == "SUCCESS" else "❌"
    print(f"\n{status_symbol} Status: {result['status']}")
    print(f"   QR Code: {result['qr_data']}")
    print(f"   Device: {result['device_id']}")
    print(f"   Timestamp: {result['timestamp']}")
    
    if result['status'] == 'SUCCESS':
        print(f"   Student: {result['student_info']['name']}")
        print(f"   Department: {result['student_info']['department']}")
        print(f"   Year: {result['student_info']['year']}")
    else:
        print(f"   Failure Reason: {result['reason']}")
    
    # Show validation steps
    print(f"\n   Validation Steps:")
    for i, step in enumerate(result['steps'], 1):
        step_name = step['step'].replace('_', ' ').title()
        step_result = step['result']
        if 'valid' in step_result:
            status = "✓" if step_result['valid'] else "✗"
        elif 'readable' in step_result:
            status = "✓" if step_result['readable'] else "✗"
        else:
            status = "✓"
        print(f"      {i}. {step_name}: {status}")


def test_valid_students():
    """Test valid student IDs"""
    print_test_header("VALID STUDENT IDS")
    
    validator = IDCardValidator()
    test_ids = ["A101", "A105", "A110", "A115", "A120"]
    
    for qr_code in test_ids:
        result = validator.verify_id_card(qr_code, device_id="D1")
        print_result(result)


def test_suspended_student():
    """Test suspended student"""
    print_test_header("SUSPENDED STUDENT (Should Fail)")
    
    validator = IDCardValidator()
    result = validator.verify_id_card("A108", device_id="D1")
    print_result(result)


def test_nonexistent_ids():
    """Test IDs not in database"""
    print_test_header("NON-EXISTENT STUDENT IDS (Should Fail)")
    
    validator = IDCardValidator()
    test_ids = ["A999", "A000", "A500", "A200"]
    
    for qr_code in test_ids:
        result = validator.verify_id_card(qr_code, device_id="D1")
        print_result(result)


def test_invalid_formats():
    """Test invalid QR code formats"""
    print_test_header("INVALID QR CODE FORMATS (Should Fail)")
    
    validator = IDCardValidator()
    test_cases = [
        ("B101", "Wrong prefix"),
        ("A1", "Too short"),
        ("A12", "Too short"),
        ("A1234", "Too long"),
        ("123", "No letter prefix"),
        ("A12B", "Non-numeric suffix"),
        ("", "Empty string"),
        ("ABCD", "All letters"),
    ]
    
    for qr_code, description in test_cases:
        print(f"\n--- {description} ---")
        result = validator.verify_id_card(qr_code, device_id="D1")
        print_result(result)


def test_multiple_devices():
    """Test same student on different devices"""
    print_test_header("SAME STUDENT - DIFFERENT DEVICES")
    
    validator = IDCardValidator()
    devices = ["D1", "D2", "D3", "D4"]
    
    for device in devices:
        result = validator.verify_id_card("A101", device_id=device)
        print(f"\n📱 Device {device}: {result['status']}")
        if result['status'] == 'SUCCESS':
            print(f"   Student: {result['student_info']['name']}")


def test_batch_validation():
    """Test batch processing"""
    print_test_header("BATCH VALIDATION (Mixed Valid/Invalid)")
    
    validator = IDCardValidator()
    
    batch_codes = [
        "A101",  # Valid
        "A102",  # Valid
        "A103",  # Valid
        "A108",  # Suspended
        "A999",  # Not found
        "B101",  # Invalid format
        "A105",  # Valid
        "A1",    # Invalid length
    ]
    
    print(f"\nProcessing {len(batch_codes)} ID cards...\n")
    results = validator.batch_verify(batch_codes, device_id="D1")
    
    # Summary
    successful = sum(1 for r in results if r['status'] == 'SUCCESS')
    failed = len(results) - successful
    
    print(f"\n{'='*70}")
    print(f"BATCH RESULTS:")
    print(f"   Total Processed: {len(results)}")
    print(f"   ✅ Successful: {successful}")
    print(f"   ❌ Failed: {failed}")
    print(f"   Success Rate: {(successful/len(results)*100):.1f}%")


def test_edge_cases():
    """Test edge cases and special scenarios"""
    print_test_header("EDGE CASES & SPECIAL SCENARIOS")
    
    validator = IDCardValidator()
    
    edge_cases = [
        ("A101", "First student in database"),
        ("A120", "Last student in database"),
        ("a101", "Lowercase (case-sensitive)"),
        ("A 101", "Space in ID"),
        ("A101 ", "Trailing space"),
        (" A101", "Leading space"),
    ]
    
    for qr_code, description in edge_cases:
        print(f"\n--- {description} ---")
        result = validator.verify_id_card(qr_code, device_id="D1")
        print_result(result)


def test_statistics_tracking():
    """Test validation statistics and logging"""
    print_test_header("STATISTICS & LOGGING")
    
    validator = IDCardValidator()
    
    # Perform multiple validations
    test_sequence = ["A101", "A102", "A108", "A999", "A103", "B101", "A104", "A105"]
    
    print("\nPerforming validation sequence...")
    for qr_code in test_sequence:
        validator.verify_id_card(qr_code, device_id="D1")
        print(f"   Validated: {qr_code}")
    
    # Get summary
    summary = validator.get_validation_summary()
    
    print(f"\n{'='*70}")
    print("VALIDATION STATISTICS:")
    print(f"   Total Validations: {summary['total_validations']}")
    print(f"   Successful: {summary['successful']}")
    print(f"   Failed: {summary['failed']}")
    print(f"   Success Rate: {summary['success_rate']}")
    
    # Save logs
    log_file = "test_validation_logs.json"
    validator.save_logs(log_file)
    
    # Show sample log entry
    print(f"\n📄 Sample Log Entry:")
    if validator.validation_logs:
        sample_log = validator.validation_logs[0]
        print(f"   Student ID: {sample_log.get('student_id', 'N/A')}")
        print(f"   Status: {sample_log['status']}")
        print(f"   Device: {sample_log['device_id']}")
        print(f"   Timestamp: {sample_log['timestamp']}")


def test_department_filtering():
    """Test students by department"""
    print_test_header("STUDENTS BY DEPARTMENT")
    
    from id_card_validator import STUDENT_DATABASE
    
    # Group by department
    departments = {}
    for student_id, info in STUDENT_DATABASE.items():
        dept = info['department']
        if dept not in departments:
            departments[dept] = []
        departments[dept].append((student_id, info['name']))
    
    for dept, students in sorted(departments.items()):
        print(f"\n{dept} Department: {len(students)} students")
        for student_id, name in students[:3]:  # Show first 3
            print(f"   {student_id}: {name}")
        if len(students) > 3:
            print(f"   ... and {len(students) - 3} more")


def run_all_tests():
    """Run complete test suite"""
    print("\n" + "="*70)
    print("🔬 ID CARD VALIDATOR - COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    test_valid_students()
    test_suspended_student()
    test_nonexistent_ids()
    test_invalid_formats()
    test_multiple_devices()
    test_batch_validation()
    test_edge_cases()
    test_statistics_tracking()
    test_department_filtering()
    
    print("\n" + "="*70)
    print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
    print("="*70)
    print("\nGenerated Files:")
    print("   📄 test_validation_logs.json - Detailed validation logs")
    print("\n")
    
    # Keep window open
    input("Press ENTER to exit...")


if __name__ == "__main__":
    run_all_tests()
