# Multi-Factor Attendance System - Anomaly Detection Module

**Team Chaos** | Hackathon Project

## 🎯 Project Overview

This module detects proxy attendance attempts in a college attendance system using rule-based anomaly detection. It provides three core components:

1. **Anomaly Detection Engine** - Analyzes multi-factor verification logs
2. **ID Card Validator** - QR code validation with 4-step verification
3. **Fingerprint Biometric Validator** - Biometric matching with liveness detection

All components feature interactive web-based testing interfaces for demos and validation.

## 🚀 Quick Start

### Prerequisites
- **Python 3.7+** (Python 3.13 recommended)
- No additional packages required (uses standard library only)

### Installation Steps

#### Option 1: Fresh Python Installation (RECOMMENDED)
1. Visit https://www.python.org/downloads/
2. Download Python 3.13 or later
3. **⚠️ CRITICAL:** Check ☑ "Add Python to PATH" during installation
4. Complete the installation
5. Restart your terminal/VS Code
6. Verify: `python --version`

#### Option 2: Using Microsoft Store
1. Open Microsoft Store
2. Search for "Python 3.13"
3. Install
4. Restart terminal

### Running the Detector

Once Python is installed:

```bash
python anomaly_detector.py
```

Expected output:
```
🔍 Starting Anomaly Detection Engine...
📥 Loading attendance logs from sample_input.json
✅ Loaded 22 attendance records
🔎 Analyzing for suspicious patterns...
⚠️  Detected 4 anomalous records
💾 Results saved to detected_anomalies.json
```

## 📁 Project Files

### Core Modules
- **anomaly_detector.py** - Main anomaly detection engine (135 lines)
- **id_card_validator.py** - QR ID card validation module (280 lines)
- **fingerprint_validator.py** - Fingerprint biometric validation (420 lines)

### Data Files
- **sample_input.json** - Test data with 22 attendance records
- **detected_anomalies.json** - Anomaly detection output (generated)

### Interactive Testing (Web Frontends)
- **id_card_tester.html** - ID card validation frontend
- **fingerprint_tester.html** - Fingerprint biometric testing frontend
- **dashboard.html** - Anomaly detection visualization

### Test Suites
- **test_id_card_comprehensive.py** - ID card tests (44 test cases)
- **test_fingerprint.py** - Fingerprint tests (19 test cases)

### Documentation
- **INSTRUCTIONS.md** - Detailed setup guide
- **HOW_TO_TEST.txt** - Testing instructions
- **MANUAL_TESTING_GUIDE.md** - Manual testing guide
- **ID_CARD_DOCS.md** - ID card module documentation

## 🔍 Detection Rules

### 5 Anomaly Types Detected:

1. **Identity Mismatch** (40 risk points)
   - Triggers when: `face_id != qr_id`
   - Indicates: Possible impersonation

2. **Biometric Failure** (30 risk points)
   - Triggers when: `fingerprint == "fail"`
   - Indicates: Failed fingerprint verification

3. **Spoof Attempt** (30 risk points)
   - Triggers when: `liveness == false`
   - Indicates: Fake face/photo used

4. **Suspicious Retries** (10 risk points)
   - Triggers when: Student attempts >3 times
   - Indicates: Multiple failed verification attempts

5. **Device Overload** (20 risk points)
   - Triggers when: Device processes >10 attempts
   - Indicates: Possible device manipulation

## 📊 Data Format

### Input (sample_input.json)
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

### Output (detected_anomalies.json)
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

## 🛠️ Troubleshooting

### Problem: "python is not recognized"

**Solution 1:** Python not in PATH
```bash
# Find Python installation
where python
# If not found, reinstall Python with "Add to PATH" checked
```

**Solution 2:** Use Python Launcher
```bash
py anomaly_detector.py
```

**Solution 3:** Use full path
```bash
C:\Users\YourName\AppData\Local\Programs\Python\Python313\python.exe anomaly_detector.py
```

### Problem: Script runs but no output

**Check if output file exists:**
```bash
dir *.json
```

**Run script with explicit output:**
```bash
python anomaly_detector.py 2>&1
```

### Problem: Import errors

The script uses only Python standard library:
- `json` - Built-in
- `collections.defaultdict` - Built-in
- `typing` - Built-in (Python 3.5+)

No `pip install` needed!

## 🧪 Testing with Custom Data

1. Create your own JSON file following the input format
2. Edit line 97 in `anomaly_detector.py`:
   ```python
   input_file = "your_custom_file.json"
   ```
3. Run the script

## 🎨 Customization

### Adjust Risk Weights (lines 11-17)
```python
RISK_WEIGHTS = {
    "identity_mismatch": 40,    # Change these values
    "biometric_failure": 30,
    "spoof_attempt": 30,
    "suspicious_retries": 10,
    "device_overload": 20
}
```

### Adjust Thresholds
- **Line 70:** Change `> 3` for suspicious retries threshold
- **Line 76:** Change `> 10` for device overload threshold

## 🎯 Hackathon Demo Tips

✅ Show the sample data first  
✅ Explain each rule type with examples  
✅ Highlight risk scoring calculation  
✅ Demonstrate easy customization  
✅ Emphasize: No ML = Fast & explainable  

## 📝 System Architecture

```
Input JSON → Load Data → Apply Rules → Calculate Risk → Output JSON
                           ↓
                  5 Rule Checks:
                  - Identity matching
                  - Biometric verification
                  - Liveness detection
                  - Retry counting
                  - Device usage analysis
```� ID Card Validator

4-step validation process:
1. **QR Code Scan** - Read student ID from QR code
2. **Format Check** - Validate ID format (A + 3 digits)
3. **Database Lookup** - Verify student exists
4. **Status Check** - Ensure account is active

**Testing:** Open `id_card_tester.html` in browser for interactive testing

## 👆 Fingerprint Biometric Validator

5-step biometric verification:
1. **Quality Check** - Ensure scan quality ≥ 60/100
2. **Template Extraction** - Extract biometric features
3. **Template Matching** - Match against enrolled templates (threshold: 85%)
4. **Liveness Detection** - Verify real finger (anti-spoof)
5. **Account Status Check** - Verify student account is active (denies suspended)

**Testing:** Open `fingerprint_tester.html` in browser for interactive testing

**Features:**
- 20 enrolled students (A101-A120)
- Quality score simulation
- Match score calculation
- Spoof attempt detection
- Batch verification support

## 🧪 Running Tests

### Anomaly Detector
```bash
python anomaly_detector.py
```

### ID Card Validator
```bash
python test_id_card_comprehensive.py
```
Expected: 44 test cases, 100% pass rate

### Fingerprint Validator
```bash
python test_fingerprint.py
```
Expected: 19 test cases, 100% pass rate

## �

## 👥 Team

**Team Chaos** - Anomaly Detection & Presentation Module

## 📄 License

Hackathon Project - Educational Use

---

**Need help?** Check [INSTRUCTIONS.md](INSTRUCTIONS.md) for detailed setup guide.

Good luck! 🎉 