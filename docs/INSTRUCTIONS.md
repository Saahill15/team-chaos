
## 🚀 How to Run

### Step 1: Ensure Python is installed
Make sure you have Python 3.7+ installed on your system.

### Step 2: Run the detection script
```bash
python anomaly_detector.py
```

That's it! The script will:
- Load attendance logs from `sample_input.json`
- Apply rule-based detection
- Save results to `detected_anomalies.json`
- Display a summary in the terminal

## 📁 Files

- **anomaly_detector.py** - Main detection engine
- **sample_input.json** - Example attendance logs for testing
- **detected_anomalies.json** - Output file (generated after running)

## 🔍 Anomaly Rules

The system detects 5 types of anomalies:

1. **Identity Mismatch** (40 points) - Face ID doesn't match QR ID
2. **Biometric Failure** (30 points) - Fingerprint verification failed
3. **Spoof Attempt** (30 points) - Liveness check failed
4. **Suspicious Retries** (10 points) - >3 attempts by same student
5. **Device Overload** (20 points) - >10 attempts from same device

## 📊 Input Format

```json
[
  {
    "student": "A101",
    "face_id": "A101",
    "qr": "A101",
    "fingerprint": "pass",
    "liveness": true,
    "device": "D1"
  }
]
```

## 📤 Output Format

```json
[
  {
    "student": "A102",
    "device": "D1",
    "anomalies": ["identity_mismatch"],
    "risk_score": 40
  }
]
```

## 🧪 Testing with Your Own Data

1. Edit `sample_input.json` or create a new JSON file
2. If using a different file, modify the `input_file` variable in `anomaly_detector.py`:
   ```python
   input_file = "your_custom_input.json"
   ```
3. Run the script

## 🎯 Hackathon Demo Tips

- Show the sample data with clear anomaly cases
- Explain each rule with visual examples
- Highlight the risk scoring system
- Demonstrate how easy it is to add new rules
- Keep it simple - no ML complexity to explain!

## ✨ Customization

To adjust risk weights, edit the `RISK_WEIGHTS` dictionary in `anomaly_detector.py`:

```python
RISK_WEIGHTS = {
    "identity_mismatch": 40,
    "biometric_failure": 30,
    "spoof_attempt": 30,
    "suspicious_retries": 10,
    "device_overload": 20
}
```

To change thresholds:
- Line 70: Change `> 3` for suspicious retries
- Line 76: Change `> 10` for device overload

Good luck with your hackathon! 🎉
