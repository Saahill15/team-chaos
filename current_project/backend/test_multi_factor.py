"""
Comprehensive Test Suite for Multi-Factor Verification System
Tests all scenarios: perfect matches, identity mismatches, partial failures, suspended accounts
"""

import json
from typing import Dict, Any
from multi_factor_verifier import MultiFactorVerifier
from student_database import STUDENT_DATABASE

def print_test_header(test_name: str):
    """Print formatted test header"""
    print("\n" + "="*80)
    print(f"TEST: {test_name}")
    print("="*80)

def print_result(result: Dict[str, Any]):
    """Print formatted test result"""
    print(f"\n Decision: {result['decision']}")
    print(f" Risk Score: {result['risk_score']}")
    print(f" Identity Check: {result['identity_check']}")
    
    print("\n Validation Results:")
    print(f"   Face Recognition: {result['face_recognition_result']['status']}")
    print(f"   ID Card: {result['id_card_result']['status']}")
    print(f"   Fingerprint: {result['fingerprint_result']['status']}")
    
    if result['anomalies']:
        print(f"\n Anomalies Detected: {len(result['anomalies'])}")
        for anomaly in result['anomalies']:
            print(f"   - {anomaly}")

def run_test(test_name: str, face_id: str, qr_id: str, fingerprint_id: str, 
             fingerprint_quality: str = "excellent", liveness_passed: bool = True) -> Dict[str, Any]:
    """Run a single verification test"""
    print_test_header(test_name)
    
    print(f"\n Input:")
    print(f"   Face ID: {face_id}")
    print(f"   QR ID: {qr_id}")
    print(f"   Fingerprint ID: {fingerprint_id}")
    print(f"   Fingerprint Quality: {fingerprint_quality}")
    print(f"   Liveness Check: {'PASS' if liveness_passed else 'FAIL'}")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id=face_id,
        qr_id=qr_id,
        fingerprint_id=fingerprint_id,
        fingerprint_quality=fingerprint_quality,
        liveness_passed=liveness_passed
    )
    
    print_result(result)
    return result

def test_perfect_match():
    """Test Case 1: All factors pass with same ID"""
    result = run_test(
        "Perfect Match - All Factors Pass",
        face_id="A101",
        qr_id="A101",
        fingerprint_id="A101",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] == "APPROVED", "Should be APPROVED"
    assert result['risk_score'] == 0, "Risk score should be 0"
    assert result['identity_check'] == "All identities match", "Identity should match"
    print("✓ Test Passed")

def test_identity_mismatch_face_vs_id():
    """Test Case 2: Face ID doesn't match QR ID (proxy attempt)"""
    result = run_test(
        "Identity Mismatch - Face vs ID Card",
        face_id="A101",
        qr_id="A102",
        fingerprint_id="A101",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED for identity mismatch"
    assert result['risk_score'] >= 40, "Risk score should include identity mismatch penalty"
    assert "Identity mismatch detected" in result['identity_check'], "Should detect mismatch"
    print("✓ Test Passed")

def test_identity_mismatch_face_vs_fingerprint():
    """Test Case 3: Face ID doesn't match Fingerprint ID (proxy attempt)"""
    result = run_test(
        "Identity Mismatch - Face vs Fingerprint",
        face_id="A101",
        qr_id="A101",
        fingerprint_id="A102",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED for identity mismatch"
    assert "Identity mismatch detected" in result['identity_check'], "Should detect mismatch"
    print("✓ Test Passed")

def test_identity_mismatch_all_different():
    """Test Case 4: All three IDs are different (severe proxy attempt)"""
    result = run_test(
        "Identity Mismatch - All Different IDs",
        face_id="A101",
        qr_id="A102",
        fingerprint_id="A103",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED for multiple mismatches"
    assert result['risk_score'] >= 80, "Risk score should be very high"
    assert "Identity mismatch detected" in result['identity_check'], "Should detect mismatch"
    print("✓ Test Passed")

def test_suspended_account():
    """Test Case 5: Valid authentication but account is suspended"""
    result = run_test(
        "Suspended Account - A108",
        face_id="A108",
        qr_id="A108",
        fingerprint_id="A108",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED for suspended account"
    assert result['risk_score'] >= 50, "Risk score should include suspension penalty"
    assert any("suspended" in anomaly.lower() for anomaly in result['anomalies']), "Should flag suspension"
    print("✓ Test Passed")

def test_poor_fingerprint_quality():
    """Test Case 6: Poor fingerprint quality"""
    result = run_test(
        "Poor Fingerprint Quality",
        face_id="A101",
        qr_id="A101",
        fingerprint_id="A101",
        fingerprint_quality="poor",
        liveness_passed=True
    )
    
    assert result['decision'] in ["DENIED", "APPROVED_WITH_WARNING"], "Should not be fully approved"
    assert result['fingerprint_result']['status'] == "FAIL", "Fingerprint should fail"
    print("✓ Test Passed")

def test_liveness_check_failed():
    """Test Case 7: Liveness check failed (spoof attempt)"""
    result = run_test(
        "Liveness Check Failed - Spoof Attempt",
        face_id="A101",
        qr_id="A101",
        fingerprint_id="A101",
        fingerprint_quality="excellent",
        liveness_passed=False
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED for spoof attempt"
    assert result['fingerprint_result']['status'] == "FAIL", "Fingerprint should fail"
    assert any("liveness" in anomaly.lower() for anomaly in result['anomalies']), "Should flag liveness"
    print("✓ Test Passed")

def test_face_recognition_fail():
    """Test Case 8: Face recognition fails"""
    result = run_test(
        "Face Recognition Failure",
        face_id="UNKNOWN",
        qr_id="A101",
        fingerprint_id="A101",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] in ["DENIED", "APPROVED_WITH_WARNING"], "Should not be fully approved"
    assert result['face_recognition_result']['status'] == "FAIL", "Face recognition should fail"
    print("✓ Test Passed")

def test_id_card_not_enrolled():
    """Test Case 9: ID card not in database"""
    result = run_test(
        "ID Card Not Enrolled",
        face_id="A101",
        qr_id="A999",
        fingerprint_id="A101",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] in ["DENIED", "APPROVED_WITH_WARNING"], "Should not be fully approved"
    assert result['id_card_result']['status'] == "FAIL", "ID card should fail"
    print("✓ Test Passed")

def test_partial_failure_face_and_id():
    """Test Case 10: Both face and ID card fail"""
    result = run_test(
        "Partial Failure - Face and ID Card Fail",
        face_id="UNKNOWN",
        qr_id="A999",
        fingerprint_id="A101",
        fingerprint_quality="excellent",
        liveness_passed=True
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED with multiple failures"
    assert result['face_recognition_result']['status'] == "FAIL", "Face should fail"
    assert result['id_card_result']['status'] == "FAIL", "ID card should fail"
    assert result['risk_score'] >= 60, "Risk score should be high"
    print("✓ Test Passed")

def test_all_factors_fail():
    """Test Case 11: All three factors fail"""
    result = run_test(
        "All Factors Fail",
        face_id="UNKNOWN",
        qr_id="A999",
        fingerprint_id="A101",
        fingerprint_quality="poor",
        liveness_passed=False
    )
    
    assert result['decision'] == "DENIED", "Should be DENIED with all failures"
    assert result['face_recognition_result']['status'] == "FAIL", "Face should fail"
    assert result['id_card_result']['status'] == "FAIL", "ID card should fail"
    assert result['fingerprint_result']['status'] == "FAIL", "Fingerprint should fail"
    assert result['risk_score'] >= 90, "Risk score should be very high"
    print("✓ Test Passed")

def test_multiple_students():
    """Test Case 12: Test with multiple different students"""
    print_test_header("Multiple Students Verification")
    
    test_students = ["A101", "A102", "A103", "A104", "A105"]
    verifier = MultiFactorVerifier()
    
    for student_id in test_students:
        print(f"\n Testing Student: {student_id}")
        result = verifier.verify_attendance(
            face_id=student_id,
            qr_id=student_id,
            fingerprint_id=student_id,
            fingerprint_quality="excellent",
            liveness_passed=True
        )
        print(f"   Decision: {result['decision']}, Risk Score: {result['risk_score']}")
        assert result['decision'] == "APPROVED", f"Student {student_id} should be approved"
    
    print("\n✓ Test Passed - All students approved")

def test_risk_score_calculations():
    """Test Case 13: Verify risk score calculations"""
    print_test_header("Risk Score Calculations")
    
    verifier = MultiFactorVerifier()
    
    # Test 1: Single failure (30 points)
    print("\n Test 1: Single factor failure (face)")
    result = verifier.verify_attendance("UNKNOWN", "A101", "A101", "excellent", True)
    print(f"   Risk Score: {result['risk_score']} (expected: 30)")
    assert result['risk_score'] == 30, "Should be 30 for single failure"
    
    # Test 2: Identity mismatch (40 points + failures)
    print("\n Test 2: Identity mismatch")
    result = verifier.verify_attendance("A101", "A102", "A101", "excellent", True)
    print(f"   Risk Score: {result['risk_score']} (expected: 40+)")
    assert result['risk_score'] >= 40, "Should be at least 40 for identity mismatch"
    
    # Test 3: Suspended account (50 points + any failures)
    print("\n Test 3: Suspended account")
    result = verifier.verify_attendance("A108", "A108", "A108", "excellent", True)
    print(f"   Risk Score: {result['risk_score']} (expected: 50+)")
    assert result['risk_score'] >= 50, "Should be at least 50 for suspended account"
    
    print("\n✓ Test Passed - Risk scores calculated correctly")

def test_batch_verification():
    """Test Case 14: Batch verification of multiple records"""
    print_test_header("Batch Verification")
    
    records = [
        {
            "id": 1,
            "face_id": "A101",
            "qr_id": "A101",
            "fingerprint_id": "A101",
            "fingerprint_quality": "excellent",
            "liveness_passed": True
        },
        {
            "id": 2,
            "face_id": "A102",
            "qr_id": "A102",
            "fingerprint_id": "A102",
            "fingerprint_quality": "good",
            "liveness_passed": True
        },
        {
            "id": 3,
            "face_id": "A103",
            "qr_id": "A104",  # Mismatch
            "fingerprint_id": "A103",
            "fingerprint_quality": "excellent",
            "liveness_passed": True
        },
        {
            "id": 4,
            "face_id": "A108",  # Suspended
            "qr_id": "A108",
            "fingerprint_id": "A108",
            "fingerprint_quality": "excellent",
            "liveness_passed": True
        }
    ]
    
    verifier = MultiFactorVerifier()
    results = verifier.batch_verify(records)
    
    print(f"\n Processed {len(results)} records")
    
    # Verify results
    assert results[0]['decision'] == "APPROVED", "Record 1 should be approved"
    assert results[1]['decision'] == "APPROVED", "Record 2 should be approved"
    assert results[2]['decision'] == "DENIED", "Record 3 should be denied (mismatch)"
    assert results[3]['decision'] == "DENIED", "Record 4 should be denied (suspended)"
    
    print("\n Results Summary:")
    for i, result in enumerate(results, 1):
        print(f"   Record {i}: {result['decision']} (Risk: {result['risk_score']})")
    
    print("\n✓ Test Passed - Batch verification working correctly")

def test_statistics():
    """Test Case 15: Statistics generation"""
    print_test_header("Statistics Generation")
    
    verifier = MultiFactorVerifier()
    
    # Perform multiple verifications
    test_data = [
        ("A101", "A101", "A101", "excellent", True),  # Approved
        ("A102", "A102", "A102", "good", True),       # Approved
        ("A103", "A104", "A103", "excellent", True),  # Denied (mismatch)
        ("A108", "A108", "A108", "excellent", True),  # Denied (suspended)
        ("UNKNOWN", "A105", "A105", "excellent", True), # Denied/Warning (face fail)
    ]
    
    for face_id, qr_id, fp_id, quality, liveness in test_data:
        verifier.verify_attendance(face_id, qr_id, fp_id, quality, liveness)
    
    stats = verifier.get_statistics()
    
    print(f"\n Statistics:")
    print(f"   Total Verifications: {stats['total_verifications']}")
    print(f"   Approved: {stats['approved']}")
    print(f"   Approved with Warning: {stats['approved_with_warning']}")
    print(f"   Denied: {stats['denied']}")
    print(f"   Average Risk Score: {stats['average_risk_score']:.2f}")
    
    assert stats['total_verifications'] == 5, "Should have 5 total verifications"
    assert stats['denied'] >= 2, "Should have at least 2 denials"
    
    print("\n✓ Test Passed - Statistics generated correctly")

def test_edge_cases():
    """Test Case 16: Edge cases and boundary conditions"""
    print_test_header("Edge Cases")
    
    verifier = MultiFactorVerifier()
    
    # Test 1: Empty IDs
    print("\n Test 1: Empty face ID")
    result = verifier.verify_attendance("", "A101", "A101", "excellent", True)
    assert result['decision'] in ["DENIED", "APPROVED_WITH_WARNING"], "Should handle empty ID"
    print(f"   Result: {result['decision']}")
    
    # Test 2: Very long ID
    print("\n Test 2: Very long ID")
    result = verifier.verify_attendance("A" * 100, "A101", "A101", "excellent", True)
    assert result['face_recognition_result']['status'] == "FAIL", "Should fail for invalid ID"
    print(f"   Result: {result['decision']}")
    
    # Test 3: Special characters in ID
    print("\n Test 3: Special characters in ID")
    result = verifier.verify_attendance("A101@#$", "A101", "A101", "excellent", True)
    assert result['face_recognition_result']['status'] == "FAIL", "Should fail for invalid ID"
    print(f"   Result: {result['decision']}")
    
    # Test 4: Invalid fingerprint quality
    print("\n Test 4: Invalid fingerprint quality")
    result = verifier.verify_attendance("A101", "A101", "A101", "invalid_quality", True)
    assert result['decision'] in ["DENIED", "APPROVED_WITH_WARNING"], "Should handle invalid quality"
    print(f"   Result: {result['decision']}")
    
    print("\n✓ Test Passed - Edge cases handled correctly")

def run_all_tests():
    """Run all test cases"""
    print("\n" + "="*80)
    print(" MULTI-FACTOR VERIFICATION SYSTEM - COMPREHENSIVE TEST SUITE")
    print("="*80)
    
    tests = [
        ("Perfect Match", test_perfect_match),
        ("Identity Mismatch - Face vs ID", test_identity_mismatch_face_vs_id),
        ("Identity Mismatch - Face vs Fingerprint", test_identity_mismatch_face_vs_fingerprint),
        ("Identity Mismatch - All Different", test_identity_mismatch_all_different),
        ("Suspended Account", test_suspended_account),
        ("Poor Fingerprint Quality", test_poor_fingerprint_quality),
        ("Liveness Check Failed", test_liveness_check_failed),
        ("Face Recognition Failure", test_face_recognition_fail),
        ("ID Card Not Enrolled", test_id_card_not_enrolled),
        ("Partial Failure - Face and ID", test_partial_failure_face_and_id),
        ("All Factors Fail", test_all_factors_fail),
        ("Multiple Students", test_multiple_students),
        ("Risk Score Calculations", test_risk_score_calculations),
        ("Batch Verification", test_batch_verification),
        ("Statistics Generation", test_statistics),
        ("Edge Cases", test_edge_cases),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"\n✗ Test Failed: {e}")
            failed += 1
        except Exception as e:
            print(f"\n✗ Test Error: {e}")
            failed += 1
    
    # Summary
    print("\n" + "="*80)
    print(" TEST SUMMARY")
    print("="*80)
    print(f"\n Total Tests: {passed + failed}")
    print(f" Passed: {passed}")
    print(f" Failed: {failed}")
    print(f" Success Rate: {(passed / (passed + failed) * 100):.1f}%")
    
    if failed == 0:
        print("\n ✓ ALL TESTS PASSED!")
    else:
        print(f"\n ✗ {failed} TEST(S) FAILED")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    run_all_tests()
