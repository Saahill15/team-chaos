"""
Test Suite for Fingerprint Biometric Validator
Multi-Factor Attendance System - Team Chaos

Comprehensive test cases for fingerprint validation module.
"""

import sys
from fingerprint_validator import FingerprintValidator
from student_database import STUDENT_DATABASE


class TestFingerprintValidator:
    """Test suite for fingerprint biometric validation."""
    
    def __init__(self):
        self.validator = FingerprintValidator()
        self.passed_tests = 0
        self.failed_tests = 0
        self.test_results = []
    
    def run_test(self, test_name: str, test_func):
        """Run a single test and track results."""
        try:
            print(f"\n{'='*70}")
            print(f"TEST: {test_name}")
            print('='*70)
            
            test_func()
            
            print(f"✅ PASSED: {test_name}")
            self.passed_tests += 1
            self.test_results.append(("PASS", test_name))
            
        except AssertionError as e:
            print(f"❌ FAILED: {test_name}")
            print(f"   Reason: {str(e)}")
            self.failed_tests += 1
            self.test_results.append(("FAIL", test_name))
        except Exception as e:
            print(f"❌ ERROR: {test_name}")
            print(f"   Error: {str(e)}")
            self.failed_tests += 1
            self.test_results.append(("ERROR", test_name))
    
    # ===========================================
    # Test Category 1: Valid Student Scenarios
    # ===========================================
    
    def test_valid_student_good_scan(self):
        """Test valid student with good quality scan."""
        result = self.validator.verify_fingerprint("A101")
        
        print(f"  Student: A101")
        print(f"  Result: {result['final_result']}")
        print(f"  Match Score: {result['match_score']}/100")
        
        assert result['final_result'] == "VERIFIED", "Should verify successfully"
        assert len(result['steps']) == 4, "Should complete all 4 steps"
        assert all(step['status'] == "PASS" for step in result['steps']), "All steps should pass"
        assert result['match_score'] >= 85, "Match score should be >= 85"
    
    def test_multiple_valid_students(self):
        """Test multiple different valid students."""
        test_students = ["A102", "A105", "A110", "A115", "A120"]
        
        for student_id in test_students:
            result = self.validator.verify_fingerprint(student_id)
            print(f"  {student_id}: {result['final_result']} (Match: {result['match_score']}%)")
            assert result['final_result'] == "VERIFIED", f"{student_id} should verify"
    
    # ===========================================
    # Test Category 2: Quality Check Failures
    # ===========================================
    
    def test_poor_quality_scan(self):
        """Test fingerprint with poor quality."""
        result = self.validator.verify_fingerprint("A103", is_good_scan=False)
        
        print(f"  Student: A103")
        print(f"  Result: {result['final_result']}")
        print(f"  Reason: {result['reason']}")
        print(f"  Quality Score: {result['steps'][0]['quality_score']}")
        
        assert result['final_result'] == "DENIED", "Should deny poor quality"
        assert result['steps'][0]['status'] == "FAIL", "Quality check should fail"
        assert "quality" in result['reason'].lower(), "Reason should mention quality"
        assert result['steps'][0]['quality_score'] < 60, "Quality score should be < 60"
    
    def test_very_poor_quality(self):
        """Test multiple students with poor quality scans."""
        test_students = ["A101", "A105", "A110"]
        
        for student_id in test_students:
            result = self.validator.verify_fingerprint(student_id, is_good_scan=False)
            print(f"  {student_id}: Quality {result['steps'][0]['quality_score']} - {result['final_result']}")
            assert result['final_result'] == "DENIED", f"{student_id} should be denied"
            assert result['steps'][0]['quality_score'] < 60, "Quality should be poor"
    
    # ===========================================
    # Test Category 3: Liveness Detection
    # ===========================================
    
    def test_fake_finger_detection(self):
        """Test detection of fake finger/spoof attempt."""
        result = self.validator.verify_fingerprint("A104", is_live=False)
        
        print(f"  Student: A104")
        print(f"  Result: {result['final_result']}")
        print(f"  Reason: {result['reason']}")
        print(f"  Liveness Check: {result['steps'][3]['status']}")
        
        assert result['final_result'] == "DENIED", "Should deny fake finger"
        assert result['steps'][3]['status'] == "FAIL", "Liveness check should fail"
        assert "liveness" in result['reason'].lower() or "spoof" in result['reason'].lower()
    
    def test_multiple_spoof_attempts(self):
        """Test multiple spoof attempts."""
        test_students = ["A106", "A107", "A109", "A111"]
        
        for student_id in test_students:
            result = self.validator.verify_fingerprint(student_id, is_live=False)
            print(f"  {student_id}: Liveness - {result['steps'][3]['status']}")
            assert result['final_result'] == "DENIED", f"Should deny spoof for {student_id}"
            assert result['steps'][3]['status'] == "FAIL", "Liveness should fail"
    
    # ===========================================
    # Test Category 4: Non-Enrolled Students
    # ===========================================
    
    def test_non_enrolled_student(self):
        """Test student not enrolled in fingerprint system."""
        result = self.validator.verify_fingerprint("A999")
        
        print(f"  Student: A999")
        print(f"  Result: {result['final_result']}")
        print(f"  Reason: {result['reason']}")
        
        assert result['final_result'] == "DENIED", "Should deny non-enrolled student"
        assert "not enrolled" in result['reason'].lower() or "not found" in result['reason'].lower()
        assert len(result['steps']) == 3, "Should stop at database lookup"
    
    def test_multiple_non_enrolled(self):
        """Test multiple non-enrolled student IDs."""
        test_students = ["A121", "A200", "A500", "B101", "C999"]
        
        for student_id in test_students:
            result = self.validator.verify_fingerprint(student_id)
            print(f"  {student_id}: {result['final_result']}")
            assert result['final_result'] == "DENIED", f"{student_id} should be denied"
            assert "enrolled" in result['reason'].lower(), "Should mention enrollment"
    
    # ===========================================
    # Test Category 5: Batch Verification
    # ===========================================
    
    def test_batch_verification_mixed(self):
        """Test batch verification with mixed results."""
        requests = [
            {"student_id": "A101", "is_good_scan": True, "is_live": True},
            {"student_id": "A102", "is_good_scan": False, "is_live": True},
            {"student_id": "A103", "is_good_scan": True, "is_live": False},
            {"student_id": "A999", "is_good_scan": True, "is_live": True},
        ]
        
        results = self.validator.batch_verify(requests)
        
        print(f"  Batch Size: {len(results)}")
        for i, result in enumerate(results):
            print(f"    {i+1}. {result['student_id']}: {result['final_result']}")
        
        assert len(results) == 4, "Should process all 4 requests"
        assert results[0]['final_result'] == "VERIFIED", "A101 should verify"
        assert results[1]['final_result'] == "DENIED", "A102 should be denied (quality)"
        assert results[2]['final_result'] == "DENIED", "A103 should be denied (liveness)"
        assert results[3]['final_result'] == "DENIED", "A999 should be denied (not enrolled)"
    
    def test_batch_all_valid(self):
        """Test batch verification with all valid students."""
        requests = [
            {"student_id": f"A{100+i}", "is_good_scan": True, "is_live": True}
            for i in range(1, 6)
        ]
        
        results = self.validator.batch_verify(requests)
        
        print(f"  Batch Size: {len(results)}")
        verified_count = sum(1 for r in results if r['final_result'] == "VERIFIED")
        print(f"  Verified: {verified_count}/{len(results)}")
        
        assert len(results) == 5, "Should process all requests"
        assert all(r['final_result'] == "VERIFIED" for r in results), "All should verify"
    
    # ===========================================
    # Test Category 6: Quality Score Ranges
    # ===========================================
    
    def test_quality_score_consistency(self):
        """Test that quality scores are consistent for same student."""
        student_id = "A101"
        
        scores = []
        for _ in range(5):
            result = self.validator.verify_fingerprint(student_id)
            scores.append(result['steps'][0]['quality_score'])
            print(f"  Scan {len(scores)}: Quality {scores[-1]}")
        
        assert len(set(scores)) == 1, "Quality scores should be consistent for same student"
        assert scores[0] >= 70, "Quality should be high for good scan"
    
    def test_quality_threshold_boundary(self):
        """Test quality scores at threshold boundary."""
        # Good scan should be >= 60
        result_good = self.validator.verify_fingerprint("A110")
        quality_good = result_good['steps'][0]['quality_score']
        
        # Poor scan should be < 60
        result_poor = self.validator.verify_fingerprint("A110", is_good_scan=False)
        quality_poor = result_poor['steps'][0]['quality_score']
        
        print(f"  Good Scan Quality: {quality_good}")
        print(f"  Poor Scan Quality: {quality_poor}")
        
        assert quality_good >= 60, "Good scan should meet threshold"
        assert quality_poor < 60, "Poor scan should fail threshold"
    
    # ===========================================
    # Test Category 7: Match Score Validation
    # ===========================================
    
    def test_match_score_high_for_same_student(self):
        """Test that match score is high for enrolled student."""
        test_students = ["A101", "A105", "A110", "A115"]
        
        for student_id in test_students:
            result = self.validator.verify_fingerprint(student_id)
            score = result['match_score']
            print(f"  {student_id}: Match Score {score}")
            assert score >= 85, f"{student_id} should have high match score"
            assert score <= 100, "Match score should not exceed 100"
    
    def test_match_score_consistency(self):
        """Test match score consistency for same student."""
        student_id = "A112"
        
        scores = []
        for _ in range(3):
            result = self.validator.verify_fingerprint(student_id)
            scores.append(result['match_score'])
            print(f"  Verification {len(scores)}: Score {scores[-1]}")
        
        assert len(set(scores)) == 1, "Match scores should be consistent"
    
    # ===========================================
    # Test Category 8: Statistics Tracking
    # ===========================================
    
    def test_statistics_tracking(self):
        """Test that validator tracks statistics correctly."""
        # Reset validator for clean stats
        validator = FingerprintValidator()
        
        # Perform various verifications
        validator.verify_fingerprint("A101")  # Success
        validator.verify_fingerprint("A102", is_good_scan=False)  # Quality fail
        validator.verify_fingerprint("A103", is_live=False)  # Liveness fail
        validator.verify_fingerprint("A999")  # Not enrolled
        
        stats = validator.get_validation_summary()
        
        print(f"  Total: {stats['total_verifications']}")
        print(f"  Successful: {stats['successful']}")
        print(f"  Failed: {stats['failed']}")
        print(f"  Quality Failures: {stats['failure_reasons']['quality_failures']}")
        print(f"  Liveness Failures: {stats['failure_reasons']['liveness_failures']}")
        print(f"  Not Enrolled: {stats['failure_reasons']['not_enrolled']}")
        
        assert stats['total_verifications'] == 4, "Should track 4 verifications"
        assert stats['successful'] == 1, "Should have 1 success"
        assert stats['failed'] == 3, "Should have 3 failures"
        assert stats['failure_reasons']['quality_failures'] == 1
        assert stats['failure_reasons']['liveness_failures'] == 1
        assert stats['failure_reasons']['not_enrolled'] == 1
    
    # ===========================================
    # Test Category 9: Edge Cases
    # ===========================================
    
    def test_combined_failures(self):
        """Test scenario with both poor quality and fake finger."""
        result = self.validator.verify_fingerprint("A113", is_good_scan=False, is_live=False)
        
        print(f"  Result: {result['final_result']}")
        print(f"  Failed at: Step {len(result['steps'])}")
        
        # Should fail at quality check first
        assert result['final_result'] == "DENIED"
        assert result['steps'][0]['status'] == "FAIL"
        assert len(result['steps']) == 1, "Should stop at first failure"
    
    def test_suspended_student(self):
        """Test that suspended students can still verify fingerprint (status checked elsewhere)."""
        result = self.validator.verify_fingerprint("A108")
        
        print(f"  Student: A108 (Suspended)")
        print(f"  Fingerprint Result: {result['final_result']}")
        
        # Fingerprint validator only checks biometric, not account status
        assert result['final_result'] == "VERIFIED", "Fingerprint should verify (status checked by ID validator)"
    
    def test_enrolled_students_count(self):
        """Test getting list of enrolled students."""
        enrolled = self.validator.get_enrolled_students()
        
        print(f"  Total Enrolled: {len(enrolled)}")
        print(f"  First 3: {[s['student_id'] for s in enrolled[:3]]}")
        
        assert len(enrolled) == 20, "Should have 20 enrolled students"
        assert all('student_id' in s for s in enrolled), "All should have student_id"
        assert all('name' in s for s in enrolled), "All should have name"
    
    def test_step_order(self):
        """Test that validation steps occur in correct order."""
        result = self.validator.verify_fingerprint("A114")
        
        step_names = [step['name'] for step in result['steps']]
        print(f"  Steps: {step_names}")
        
        assert "Quality Check" in step_names[0]
        assert "Template Extraction" in step_names[1]
        assert "Template Matching" in step_names[2]
        assert "Liveness Detection" in step_names[3]
    
    # ===========================================
    # Test Execution
    # ===========================================
    
    def run_all_tests(self):
        """Run all test categories."""
        print("\n" + "="*70)
        print("  FINGERPRINT VALIDATOR - COMPREHENSIVE TEST SUITE")
        print("  Team Chaos - Multi-Factor Attendance System")
        print("="*70)
        
        # Category 1: Valid Students
        print("\n📁 CATEGORY 1: Valid Student Scenarios")
        self.run_test("Valid student with good scan", self.test_valid_student_good_scan)
        self.run_test("Multiple valid students", self.test_multiple_valid_students)
        
        # Category 2: Quality Failures
        print("\n📁 CATEGORY 2: Quality Check Failures")
        self.run_test("Poor quality scan", self.test_poor_quality_scan)
        self.run_test("Multiple poor quality scans", self.test_very_poor_quality)
        
        # Category 3: Liveness Detection
        print("\n📁 CATEGORY 3: Liveness Detection")
        self.run_test("Fake finger detection", self.test_fake_finger_detection)
        self.run_test("Multiple spoof attempts", self.test_multiple_spoof_attempts)
        
        # Category 4: Non-Enrolled
        print("\n📁 CATEGORY 4: Non-Enrolled Students")
        self.run_test("Non-enrolled student", self.test_non_enrolled_student)
        self.run_test("Multiple non-enrolled IDs", self.test_multiple_non_enrolled)
        
        # Category 5: Batch Verification
        print("\n📁 CATEGORY 5: Batch Verification")
        self.run_test("Batch verification with mixed results", self.test_batch_verification_mixed)
        self.run_test("Batch verification all valid", self.test_batch_all_valid)
        
        # Category 6: Quality Scores
        print("\n📁 CATEGORY 6: Quality Score Validation")
        self.run_test("Quality score consistency", self.test_quality_score_consistency)
        self.run_test("Quality threshold boundary", self.test_quality_threshold_boundary)
        
        # Category 7: Match Scores
        print("\n📁 CATEGORY 7: Match Score Validation")
        self.run_test("High match scores for enrolled students", self.test_match_score_high_for_same_student)
        self.run_test("Match score consistency", self.test_match_score_consistency)
        
        # Category 8: Statistics
        print("\n📁 CATEGORY 8: Statistics Tracking")
        self.run_test("Statistics tracking", self.test_statistics_tracking)
        
        # Category 9: Edge Cases
        print("\n📁 CATEGORY 9: Edge Cases")
        self.run_test("Combined failures", self.test_combined_failures)
        self.run_test("Suspended student fingerprint", self.test_suspended_student)
        self.run_test("Enrolled students count", self.test_enrolled_students_count)
        self.run_test("Validation step order", self.test_step_order)
        
        # Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test execution summary."""
        total = self.passed_tests + self.failed_tests
        pass_rate = (self.passed_tests / total * 100) if total > 0 else 0
        
        print("\n" + "="*70)
        print("  TEST EXECUTION SUMMARY")
        print("="*70)
        print(f"\n  Total Tests: {total}")
        print(f"  ✅ Passed: {self.passed_tests}")
        print(f"  ❌ Failed: {self.failed_tests}")
        print(f"  📊 Pass Rate: {pass_rate:.1f}%")
        
        if self.failed_tests > 0:
            print("\n  Failed Tests:")
            for status, name in self.test_results:
                if status in ["FAIL", "ERROR"]:
                    print(f"    ❌ {name}")
        
        print("\n" + "="*70)
        
        if self.failed_tests == 0:
            print("  🎉 ALL TESTS PASSED! 🎉")
        else:
            print("  ⚠️  SOME TESTS FAILED")
        
        print("="*70 + "\n")


def main():
    """Run the test suite."""
    test_suite = TestFingerprintValidator()
    test_suite.run_all_tests()
    
    input("Press Enter to exit...")
    
    # Exit with appropriate code
    sys.exit(0 if test_suite.failed_tests == 0 else 1)


if __name__ == "__main__":
    main()
