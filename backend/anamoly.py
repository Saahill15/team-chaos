import json
from collections import defaultdict

def detect_anomalies(attendance_logs):
    """
    Rule-based anomaly detection for attendance system.
    Returns list of detected anomalies with risk scores.
    """
    anomalies = []
    
    # Track retries and device usage
    student_attempts = defaultdict(int)
    device_attempts = defaultdict(int)
    
    # Severity weights
    WEIGHTS = {
        'identity_mismatch': 40,
        'biometric_failure': 30,
        'spoof_attempt': 30,
        'suspicious_retries': 10,
        'device_overload': 20
    }
    
    # Count attempts
    for log in attendance_logs:
        student_attempts[log['student']] += 1
        device_attempts[log['device']] += 1
    
    # Analyze each log entry
    for log in attendance_logs:
        detected = []
        risk_score = 0
        
        # Rule 1: Identity mismatch
        if log['face_id'] != log['qr']:
            detected.append('identity_mismatch')
            risk_score += WEIGHTS['identity_mismatch']
        
        # Rule 2: Biometric failure
        if log['fingerprint'] == 'fail':
            detected.append('biometric_failure')
            risk_score += WEIGHTS['biometric_failure']
        
        # Rule 3: Spoof attempt
        if not log['liveness']:
            detected.append('spoof_attempt')
            risk_score += WEIGHTS['spoof_attempt']
        
        # Rule 4: Suspicious retries
        if student_attempts[log['student']] > 3:
            if 'suspicious_retries' not in detected:
                detected.append('suspicious_retries')
                risk_score += WEIGHTS['suspicious_retries']
        
        # Rule 5: Device overload
        if device_attempts[log['device']] > 10:
            if 'device_overload' not in detected:
                detected.append('device_overload')
                risk_score += WEIGHTS['device_overload']
        
        # Add to anomalies if any detected
        if detected:
            anomalies.append({
                'student': log['student'],
                'device': log['device'],
                'anomalies': detected,
                'risk_score': risk_score
            })
    
    return anomalies


def main():
    # Load input JSON
    with open('attendance_input.json', 'r') as f:
        attendance_logs = json.load(f)
    
    # Detect anomalies
    results = detect_anomalies(attendance_logs)
    
    # Save output JSON
    with open('anomaly_output.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"✓ Processed {len(attendance_logs)} attendance logs")
    print(f"✓ Detected {len(results)} anomalies")
    print(f"✓ Results saved to 'anomaly_output.json'")


if __name__ == '__main__':
    main()