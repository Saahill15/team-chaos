"""
Multi-Factor Verification System - Interactive Demo
Demonstrates real-world attendance verification scenarios
"""

import json
from multi_factor_verifier import MultiFactorVerifier
from student_database import STUDENT_DATABASE


def print_banner():
    """Print demo banner"""
    print("\n" + "="*80)
    print(" "*20 + "MULTI-FACTOR ATTENDANCE VERIFICATION SYSTEM")
    print(" "*30 + "Interactive Demo")
    print("="*80)


def print_section(title: str):
    """Print section header"""
    print("\n" + "-"*80)
    print(f" {title}")
    print("-"*80)


def print_verification_result(result: dict, scenario: str):
    """Print formatted verification result"""
    print(f"\n📋 Scenario: {scenario}")
    print(f"\n Decision: {result['decision']}")
    
    # Color-coded decision
    if result['decision'] == 'APPROVED':
        print(" ✓ Status: ATTENDANCE APPROVED")
    elif result['decision'] == 'DENIED':
        print(" ✗ Status: ATTENDANCE DENIED")
    else:
        print(" ⚠ Status: APPROVED WITH WARNING")
    
    print(f"\n Risk Score: {result['risk_score']}/170")
    print(f" Identity Consistent: {'YES ✓' if result['identity_consistent'] else 'NO ✗'}")
    
    print("\n Validation Details:")
    for factor, details in result['validation_results'].items():
        status = '✓' if details['valid'] else '✗'
        print(f"   {status} {factor.replace('_', ' ').title()}: {details['message']}")
    
    if result['anomalies']:
        print(f"\n Anomalies Detected ({len(result['anomalies'])}):")
        for anomaly in result['anomalies']:
            print(f"   ⚠ {anomaly}")
    
    print("\n" + "-"*80)


def demo_1_perfect_attendance():
    """Demo 1: Perfect attendance scenario"""
    print_section("DEMO 1: Perfect Attendance - All Factors Valid")
    
    print("\n Student: A101 (Rahul Sharma)")
    print(" - ID card scan: Valid QR code")
    print(" - Face recognition: Successful")
    print(" - Fingerprint: High quality (95%), liveness passed")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A101",
        qr_id="A101",
        fingerprint_id="A101",
        fingerprint_quality=95,
        liveness_passed=True
    )
    
    print_verification_result(result, "Legitimate student with all valid credentials")


def demo_2_proxy_attempt():
    """Demo 2: Proxy attendance attempt"""
    print_section("DEMO 2: Identity Mismatch - Proxy Attendance Attempt")
    
    print("\n Attempted Entry:")
    print(" - ID card scan: A104 (Amit Kumar) ⚠")
    print(" - Face recognition: A103 (Priya Patel)")
    print(" - Fingerprint: A103 (Priya Patel)")
    print("\n Analysis: Student A103 is using A104's ID card to mark attendance for friend")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A103",
        qr_id="A104",
        fingerprint_id="A103",
        fingerprint_quality=90,
        liveness_passed=True
    )
    
    print_verification_result(result, "Proxy attendance attempt detected through identity mismatch")


def demo_3_suspended_account():
    """Demo 3: Suspended student attempt"""
    print_section("DEMO 3: Suspended Account - Disciplinary Action")
    
    print("\n Student: A108 (Karan Mehta)")
    print(" - ID card scan: Valid")
    print(" - Face recognition: Successful")
    print(" - Fingerprint: Valid (87%)")
    print(" - Account Status: SUSPENDED ⚠")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A108",
        qr_id="A108",
        fingerprint_id="A108",
        fingerprint_quality=87,
        liveness_passed=True
    )
    
    print_verification_result(result, "Suspended student attempting attendance")


def demo_4_poor_biometrics():
    """Demo 4: Poor fingerprint quality"""
    print_section("DEMO 4: Poor Biometric Quality")
    
    print("\n Student: A107 (Deepak Singh)")
    print(" - ID card scan: Valid")
    print(" - Face recognition: Successful")
    print(" - Fingerprint: Poor quality (45%) ⚠")
    print("\n Issue: Dirty or damaged fingerprint sensor, or injured finger")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A107",
        qr_id="A107",
        fingerprint_id="A107",
        fingerprint_quality=45,
        liveness_passed=True
    )
    
    print_verification_result(result, "Poor fingerprint quality - needs re-scan")


def demo_5_spoof_attempt():
    """Demo 5: Spoof attack detection"""
    print_section("DEMO 5: Liveness Detection - Spoof Attempt")
    
    print("\n Attempted Entry:")
    print(" - ID card scan: Valid")
    print(" - Face recognition: Successful")
    print(" - Fingerprint: High quality (91%)")
    print(" - Liveness check: FAILED ⚠")
    print("\n Analysis: Possible use of fake fingerprint (silicone mold or photo)")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A109",
        qr_id="A109",
        fingerprint_id="A109",
        fingerprint_quality=91,
        liveness_passed=False
    )
    
    print_verification_result(result, "Spoof attack detected by liveness check")


def demo_6_partial_failure():
    """Demo 6: Partial factor failure"""
    print_section("DEMO 6: Partial Validation Failure")
    
    print("\n Attempted Entry:")
    print(" - ID card scan: Valid")
    print(" - Face recognition: FAILED ⚠")
    print(" - Fingerprint: Valid (85%)")
    print("\n Issue: Face recognition failed - poor lighting or obstruction")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="INVALID_FACE",
        qr_id="A111",
        fingerprint_id="A111",
        fingerprint_quality=85,
        liveness_passed=True
    )
    
    print_verification_result(result, "Face recognition failure with other factors valid")


def demo_7_borderline_case():
    """Demo 7: Borderline approval with warning"""
    print_section("DEMO 7: Borderline Case - Approved with Warning")
    
    print("\n Student: A110 (Sneha Reddy)")
    print(" - ID card scan: Valid")
    print(" - Face recognition: Successful")
    print(" - Fingerprint: Borderline quality (68%) ⚠")
    print("\n Analysis: Quality just above threshold - approved but flagged for review")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A110",
        qr_id="A110",
        fingerprint_id="A110",
        fingerprint_quality=68,
        liveness_passed=True
    )
    
    print_verification_result(result, "Borderline fingerprint quality - approved with warning")


def demo_8_complex_attack():
    """Demo 8: Sophisticated multi-vector attack"""
    print_section("DEMO 8: Complex Attack - Multiple Violations")
    
    print("\n Attempted Entry:")
    print(" - ID card scan: A109 (Neha Sharma) ⚠")
    print(" - Face recognition: A108 (Karan Mehta - SUSPENDED)")
    print(" - Fingerprint: A110 (Sneha Reddy), Poor quality (45%) ⚠")
    print(" - Liveness check: FAILED ⚠")
    print("\n Analysis: Suspended student using others' credentials with fake fingerprint")
    
    verifier = MultiFactorVerifier()
    result = verifier.verify_attendance(
        face_id="A108",
        qr_id="A109",
        fingerprint_id="A110",
        fingerprint_quality=45,
        liveness_passed=False
    )
    
    print_verification_result(result, "Sophisticated attack with multiple violations")


def demo_9_batch_processing():
    """Demo 9: Batch verification from JSON file"""
    print_section("DEMO 9: Batch Processing - Class Attendance")
    
    print("\n Processing attendance records from: batch_attendance_records.json")
    print(" Loading 15 attendance verification requests...")
    
    try:
        with open('batch_attendance_records.json', 'r') as f:
            data = json.load(f)
        
        records = data['records']
        print(f"\n Session: {data['session']}")
        print(f" Course: {data['course']}")
        print(f" Date: {data['date']}")
        print(f" Total Students: {len(records)}")
        
        verifier = MultiFactorVerifier()
        results = verifier.batch_verify(records)
        
        # Count results
        approved = sum(1 for r in results if r['decision'] == 'APPROVED')
        approved_warning = sum(1 for r in results if r['decision'] == 'APPROVED_WITH_WARNING')
        denied = sum(1 for r in results if r['decision'] == 'DENIED')
        
        print(f"\n Batch Verification Results:")
        print(f"   ✓ Approved: {approved}")
        print(f"   ⚠ Approved with Warning: {approved_warning}")
        print(f"   ✗ Denied: {denied}")
        
        # Show first few results
        print(f"\n Sample Results (first 5):")
        for i, result in enumerate(results[:5], 1):
            record = records[i-1]
            status_icon = '✓' if result['decision'] == 'APPROVED' else ('⚠' if 'WARNING' in result['decision'] else '✗')
            print(f"   {status_icon} {record['timestamp']} | {record.get('face_id', 'N/A')} | {result['decision']} | Risk: {result['risk_score']}")
        
        # Get statistics
        print("\n" + "-"*80)
        stats = verifier.get_statistics()
        print(f"\n Session Statistics:")
        print(f"   Total Verifications: {stats['total_verifications']}")
        print(f"   Approval Rate: {stats['approval_rate']}")
        print(f"   Average Risk Score: {stats['average_risk_score']:.1f}")
        print(f"   Identity Mismatches: {stats.get('identity_mismatches', 0)}")
        print(f"   Suspended Accounts: {stats.get('suspended_accounts', 0)}")
        
    except FileNotFoundError:
        print(" ✗ Error: batch_attendance_records.json not found")
        print(" Please ensure the file exists in the current directory")


def demo_10_statistics_report():
    """Demo 10: Generate comprehensive report"""
    print_section("DEMO 10: System Statistics & Report Generation")
    
    print("\n Generating comprehensive verification report...")
    
    # Perform various verifications
    verifier = MultiFactorVerifier()
    
    test_cases = [
        ("A101", "A101", "A101", 95, True),
        ("A102", "A103", "A102", 88, True),
        ("A108", "A108", "A108", 87, True),
        ("A104", "A104", "A104", 50, True),
        ("A105", "A105", "A105", 92, False),
    ]
    
    for face, qr, fp, quality, liveness in test_cases:
        verifier.verify_attendance(face, qr, fp, quality, liveness)
    
    # Generate report
    report = verifier.generate_report()
    
    print(f"\n Report Summary:")
    print(f"   Total Verifications: {report['summary']['total_verifications']}")
    print(f"   Approved: {report['summary']['approved']}")
    print(f"   Denied: {report['summary']['denied']}")
    print(f"   Warnings: {report['summary']['warnings']}")
    print(f"   Approval Rate: {report['summary']['approval_rate']}")
    print(f"   Average Risk Score: {report['summary']['average_risk_score']:.1f}")
    
    # Save report
    with open('multi_factor_demo_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n 📄 Full report saved to: multi_factor_demo_report.json")


def interactive_menu():
    """Interactive demo menu"""
    print_banner()
    
    while True:
        print("\n\n" + "="*80)
        print(" SELECT DEMO SCENARIO")
        print("="*80)
        print("\n 1. Perfect Attendance - All Factors Valid")
        print(" 2. Identity Mismatch - Proxy Attendance Attempt")
        print(" 3. Suspended Account - Disciplinary Action")
        print(" 4. Poor Biometric Quality")
        print(" 5. Spoof Attack Detection")
        print(" 6. Partial Validation Failure")
        print(" 7. Borderline Case - Approved with Warning")
        print(" 8. Complex Attack - Multiple Violations")
        print(" 9. Batch Processing - Class Attendance")
        print(" 10. System Statistics & Report Generation")
        print("\n 0. Run All Demos")
        print(" Q. Quit")
        
        choice = input("\n Enter your choice: ").strip().upper()
        
        if choice == 'Q':
            print("\n Exiting demo. Thank you!")
            break
        elif choice == '0':
            run_all_demos()
        elif choice == '1':
            demo_1_perfect_attendance()
        elif choice == '2':
            demo_2_proxy_attempt()
        elif choice == '3':
            demo_3_suspended_account()
        elif choice == '4':
            demo_4_poor_biometrics()
        elif choice == '5':
            demo_5_spoof_attempt()
        elif choice == '6':
            demo_6_partial_failure()
        elif choice == '7':
            demo_7_borderline_case()
        elif choice == '8':
            demo_8_complex_attack()
        elif choice == '9':
            demo_9_batch_processing()
        elif choice == '10':
            demo_10_statistics_report()
        else:
            print("\n Invalid choice. Please try again.")
        
        input("\n Press Enter to continue...")


def run_all_demos():
    """Run all demos sequentially"""
    print_banner()
    print("\n Running all demo scenarios...")
    
    demo_1_perfect_attendance()
    input("\n Press Enter to continue to next demo...")
    
    demo_2_proxy_attempt()
    input("\n Press Enter to continue to next demo...")
    
    demo_3_suspended_account()
    input("\n Press Enter to continue to next demo...")
    
    demo_4_poor_biometrics()
    input("\n Press Enter to continue to next demo...")
    
    demo_5_spoof_attempt()
    input("\n Press Enter to continue to next demo...")
    
    demo_6_partial_failure()
    input("\n Press Enter to continue to next demo...")
    
    demo_7_borderline_case()
    input("\n Press Enter to continue to next demo...")
    
    demo_8_complex_attack()
    input("\n Press Enter to continue to next demo...")
    
    demo_9_batch_processing()
    input("\n Press Enter to continue to next demo...")
    
    demo_10_statistics_report()
    
    print("\n" + "="*80)
    print(" ALL DEMOS COMPLETED")
    print("="*80)


if __name__ == "__main__":
    try:
        interactive_menu()
    except KeyboardInterrupt:
        print("\n\n Demo interrupted by user. Exiting...")
    except Exception as e:
        print(f"\n\n Error occurred: {e}")
        print(" Please check that all required files are present.")
