"""
Anomaly Detection Engine for Multi-Factor Attendance System
Rule-based detection with JSON input/output
"""

import json
from collections import defaultdict
from typing import List, Dict, Any


# Risk scoring weights
RISK_WEIGHTS = {
    "identity_mismatch": 40,
    "biometric_failure": 30,
    "spoof_attempt": 30,
    "suspicious_retries": 10,
    "device_overload": 20
}


def load_attendance_logs(input_file: str) -> List[Dict[str, Any]]:
    """Load attendance logs from JSON file."""
    with open(input_file, 'r') as f:
        return json.load(f)


def detect_anomalies(logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Apply rule-based anomaly detection on attendance logs.
    
    Rules:
    1. Identity mismatch: face_id != qr_id
    2. Biometric failure: fingerprint == "fail"
    3. Spoof attempt: liveness == False
    4. Suspicious retries: >3 attempts by same student
    5. Device overload: >10 attempts by same device
    """
    
    # Track counts for pattern-based rules
    student_attempts = defaultdict(int)
    device_attempts = defaultdict(int)
    
    # First pass: count attempts
    for log in logs:
        student_attempts[log['student']] += 1
        device_attempts[log['device']] += 1
    
    # Second pass: detect anomalies
    anomalies = []
    
    for log in logs:
        student = log['student']
        device = log['device']
        detected_anomalies = []
        risk_score = 0
        
        # Rule 1: Identity mismatch
        if log['face_id'] != log['qr']:
            detected_anomalies.append("identity_mismatch")
            risk_score += RISK_WEIGHTS["identity_mismatch"]
        
        # Rule 2: Biometric failure
        if log['fingerprint'] == "fail":
            detected_anomalies.append("biometric_failure")
            risk_score += RISK_WEIGHTS["biometric_failure"]
        
        # Rule 3: Spoof attempt
        if log['liveness'] == False:
            detected_anomalies.append("spoof_attempt")
            risk_score += RISK_WEIGHTS["spoof_attempt"]
        
        # Rule 4: Suspicious retries (>3 attempts)
        if student_attempts[student] > 3:
            if "suspicious_retries" not in detected_anomalies:
                detected_anomalies.append("suspicious_retries")
                risk_score += RISK_WEIGHTS["suspicious_retries"]
        
        # Rule 5: Device overload (>10 attempts)
        if device_attempts[device] > 10:
            if "device_overload" not in detected_anomalies:
                detected_anomalies.append("device_overload")
                risk_score += RISK_WEIGHTS["device_overload"]
        
        # Only add to output if anomalies detected
        if detected_anomalies:
            anomalies.append({
                "student": student,
                "device": device,
                "anomalies": detected_anomalies,
                "risk_score": risk_score
            })
    
    return anomalies


def save_anomalies(anomalies: List[Dict[str, Any]], output_file: str):
    """Save detected anomalies to JSON file."""
    with open(output_file, 'w') as f:
        json.dump(anomalies, f, indent=2)


def main():
    """Main execution function."""
    input_file = "sample_input.json"
    output_file = "detected_anomalies.json"
    
    print("🔍 Starting Anomaly Detection Engine...")
    print(f"📥 Loading attendance logs from {input_file}")
    
    # Load logs
    logs = load_attendance_logs(input_file)
    print(f"✅ Loaded {len(logs)} attendance records")
    
    # Detect anomalies
    print("🔎 Analyzing for suspicious patterns...")
    anomalies = detect_anomalies(logs)
    print(f"⚠️  Detected {len(anomalies)} anomalous records")
    
    # Save results
    save_anomalies(anomalies, output_file)
    print(f"💾 Results saved to {output_file}")
    
    # Display summary
    print("\n📊 SUMMARY:")
    print(f"   Total records analyzed: {len(logs)}")
    print(f"   Anomalies detected: {len(anomalies)}")
    
    if anomalies:
        print("\n🚨 HIGH RISK CASES:")
        high_risk = [a for a in anomalies if a['risk_score'] >= 50]
        for case in high_risk:
            print(f"   • Student {case['student']}: {case['anomalies']} (Risk: {case['risk_score']})")


if __name__ == "__main__":
    main()
