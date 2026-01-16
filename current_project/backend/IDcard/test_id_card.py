"""
Test ID Card Validation System
Quick test to verify ID card validator functionality
"""

from id_card_validator import IDCardValidator, STUDENT_DATABASE


def test_single_validation():
    """Test single ID card validation"""
    print("\n" + "="*60)
    print("TEST 1: Single ID Card Validation")
    print("="*60)
    
    validator = IDCardValidator()
    
    # Test valid card
    result = validator.verify_id_card("A101", device_id="D1")
    print(f"\n✓ Student ID: {result['student_id']}")
    print(f"✓ Status: {result['status']}")
    print(f"✓ Name: {result['student_info']['name']}")
    print(f"✓ Department: {result['student_info']['department']}")


def test_invalid_cards():
    """Test invalid ID cards"""
    print("\n" + "="*60)
    print("TEST 2: Invalid ID Card Scenarios")
    print("="*60)
    
    validator = IDCardValidator()
    
    test_cases = [
        ("A999", "Non-existent student"),
        ("A108", "Suspended student"),
        ("B101", "Invalid format"),
        ("123", "Wrong format"),
    ]
    
    for qr_code, description in test_cases:
        result = validator.verify_id_card(qr_code, device_id="D1")
        print(f"\n✗ Test: {description}")
        print(f"  QR Code: {qr_code}")
        print(f"  Status: {result['status']}")
        if result['status'] == 'FAILED':
            print(f"  Reason: {result['reason']}")


def test_batch_validation():
    """Test batch validation"""
    print("\n" + "="*60)
    print("TEST 3: Batch Validation")
    print("="*60)
    
    validator = IDCardValidator()
    
    # Mix of valid and invalid cards
    qr_codes = ["A101", "A102", "A103", "A104", "A105"]
    
    results = validator.batch_verify(qr_codes, device_id="D2")
    
    summary = validator.get_validation_summary()
    print(f"\n📊 Success Rate: {summary['success_rate']}")


def test_database_lookup():
    """Test database operations"""
    print("\n" + "="*60)
    print("TEST 4: Student Database Lookup")
    print("="*60)
    
    print(f"\n📚 Total students in database: {len(STUDENT_DATABASE)}")
    print("\nSample students:")
    
    for student_id in list(STUDENT_DATABASE.keys())[:5]:
        info = STUDENT_DATABASE[student_id]
        print(f"  {student_id}: {info['name']} - {info['department']} Year {info['year']}")


if __name__ == "__main__":
    print("\n🔬 ID CARD VALIDATOR - TEST SUITE")
    print("="*60)
    
    test_single_validation()
    test_invalid_cards()
    test_batch_validation()
    test_database_lookup()
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60)
    
    # Keep window open
    input("\nPress ENTER to exit...")
