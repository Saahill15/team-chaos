"""
TEST SCRIPT: QR-Locked Multi-Factor Verification
Demonstrates the enhanced security where biometrics must match QR code student ID

Run this to test the enhanced security logic.
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from multi_factor_verifier import MultiFactorVerifier
from student_database import STUDENT_DATABASE

def print_banner(title):
    """Print a formatted banner"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")

def print_result(result):
    """Print verification result in a formatted way"""
    print(f"🔐 Security Mode: {result.get('security_mode', 'N/A')}")
    print(f"📊 Final Decision: {result['final_decision']}")
    print(f"💬 Reason: {result['reason']}")
    print(f"⚠️  Risk Score: {result['risk_score']}")
    print(f"🚨 Anomalies: {', '.join(result['anomalies']) if result['anomalies'] else 'None'}")
    
    if result.get('student_info'):
        info = result['student_info']
        print(f"\n👤 Student Info:")
        print(f"   ID: {info['id']}")
        print(f"   Name: {info['name']}")
        print(f"   Department: {info['department']}")
        print(f"   Year: {info['year']}")
        print(f"   Status: {info['status']}")

def test_case_1_legitimate_student():
    """Test Case 1: Legitimate student - All IDs match"""
    print_banner("TEST CASE 1: Legitimate Student (All IDs Match)")
    
    verifier = MultiFactorVerifier()
    
    # Student uses their own QR code, face, and fingerprint
    result = verifier.verify_attendance(
        qr_id="S001",           # QR code shows S001
        face_id="S001",         # Face recognized as S001
        fingerprint_id="S001",  # Fingerprint matches S001
        enforce_qr_lock=True    # Enhanced security mode
    )
    
    print_result(result)
    print("\n✅ EXPECTED: APPROVED - All factors belong to the same student")
    print(f"✅ ACTUAL: {result['final_decision']}")
    assert result['final_decision'] == "APPROVED", "Should approve legitimate student"

def test_case_2_qr_code_theft_face_mismatch():
    """Test Case 2: Student A scans Student B's QR code and uses own face"""
    print_banner("TEST CASE 2: QR Code Theft - Face Mismatch")
    
    verifier = MultiFactorVerifier()
    
    # Student A (S002) scans Student B's (S001) QR code
    result = verifier.verify_attendance(
        qr_id="S001",           # QR code shows S001 (Student B's card)
        face_id="S002",         # Face recognized as S002 (Student A's face)
        fingerprint_id="S001",  # Fingerprint S001
        enforce_qr_lock=True    # Enhanced security mode
    )
    
    print_result(result)
    print("\n❌ EXPECTED: DENIED - Face doesn't match QR code student")
    print(f"❌ ACTUAL: {result['final_decision']}")
    assert result['final_decision'] == "DENIED", "Should deny face mismatch"
    assert "face_qr_mismatch" in result['anomalies'], "Should detect face mismatch anomaly"

def test_case_3_qr_code_theft_fingerprint_mismatch():
    """Test Case 3: Student A scans Student B's QR code, correct face but wrong fingerprint"""
    print_banner("TEST CASE 3: QR Code Theft - Fingerprint Mismatch")
    
    verifier = MultiFactorVerifier()
    
    # Student A (S002) scans Student B's (S001) QR code
    result = verifier.verify_attendance(
        qr_id="S001",           # QR code shows S001 (Student B's card)
        face_id="S001",         # Face shows S001 (somehow passed)
        fingerprint_id="S002",  # Fingerprint is S002 (Student A's fingerprint)
        enforce_qr_lock=True    # Enhanced security mode
    )
    
    print_result(result)
    print("\n❌ EXPECTED: DENIED - Fingerprint doesn't match QR code student")
    print(f"❌ ACTUAL: {result['final_decision']}")
    assert result['final_decision'] == "DENIED", "Should deny fingerprint mismatch"
    assert "fingerprint_qr_mismatch" in result['anomalies'], "Should detect fingerprint mismatch"

def test_case_4_multiple_students_different_ids():
    """Test Case 4: Three different students' IDs - Maximum security violation"""
    print_banner("TEST CASE 4: Multiple Identity Fraud - All IDs Different")
    
    verifier = MultiFactorVerifier()
    
    # Worst case: Three different people involved
    result = verifier.verify_attendance(
        qr_id="S001",           # QR code from Student 1
        face_id="S002",         # Face of Student 2
        fingerprint_id="S003",  # Fingerprint of Student 3
        enforce_qr_lock=True    # Enhanced security mode
    )
    
    print_result(result)
    print("\n❌ EXPECTED: DENIED - Multiple identity violations")
    print(f"❌ ACTUAL: {result['final_decision']}")
    assert result['final_decision'] == "DENIED", "Should deny multiple ID mismatch"
    assert result['risk_score'] >= 100, "Risk score should be maximum"

def test_case_5_legacy_mode_without_qr_lock():
    """Test Case 5: Legacy mode without QR lock (less secure but backward compatible)"""
    print_banner("TEST CASE 5: Legacy Mode - QR Lock Disabled")
    
    verifier = MultiFactorVerifier()
    
    # Test with QR lock disabled (old behavior)
    result = verifier.verify_attendance(
        qr_id="S001",
        face_id="S001",
        fingerprint_id="S001",
        enforce_qr_lock=False   # Legacy mode (less secure)
    )
    
    print_result(result)
    print("\n✅ EXPECTED: APPROVED - Legacy mode allows traditional multi-factor")
    print(f"✅ ACTUAL: {result['final_decision']}")
    print("⚠️  Note: This mode is less secure - QR lock is recommended")

def test_case_6_suspended_account():
    """Test Case 6: Legitimate student but account is suspended"""
    print_banner("TEST CASE 6: Suspended Account")
    
    verifier = MultiFactorVerifier()
    
    # Student S003 is suspended
    result = verifier.verify_attendance(
        qr_id="S003",           # Suspended student
        face_id="S003",
        fingerprint_id="S003",
        enforce_qr_lock=True
    )
    
    print_result(result)
    print("\n❌ EXPECTED: DENIED - Account is suspended")
    print(f"❌ ACTUAL: {result['final_decision']}")
    assert result['final_decision'] == "DENIED", "Should deny suspended accounts"

def run_all_tests():
    """Run all test cases"""
    print("\n" + "🔐" * 40)
    print("  ENHANCED SECURITY TEST SUITE")
    print("  QR-Locked Multi-Factor Verification")
    print("🔐" * 40)
    
    tests = [
        test_case_1_legitimate_student,
        test_case_2_qr_code_theft_face_mismatch,
        test_case_3_qr_code_theft_fingerprint_mismatch,
        test_case_4_multiple_students_different_ids,
        test_case_5_legacy_mode_without_qr_lock,
        test_case_6_suspended_account
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
            print("\n✅ TEST PASSED\n")
        except AssertionError as e:
            failed += 1
            print(f"\n❌ TEST FAILED: {e}\n")
        except Exception as e:
            failed += 1
            print(f"\n💥 TEST ERROR: {e}\n")
    
    # Summary
    print_banner("TEST SUMMARY")
    print(f"Total Tests: {len(tests)}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"Success Rate: {(passed/len(tests)*100):.1f}%")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! Enhanced security is working correctly.")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please review the implementation.")

if __name__ == "__main__":
    run_all_tests()
