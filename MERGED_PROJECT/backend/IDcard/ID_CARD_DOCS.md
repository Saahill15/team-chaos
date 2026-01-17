# ID Card Validation Module - Documentation

## 🎯 Overview
This module handles ID card authentication through simulated QR code scanning and validation for the multi-factor attendance system.

## 📋 Features

### 1. QR Code Scanning Simulation
- Simulates physical QR code scanning from student ID cards
- Returns scan quality metrics (excellent/good/fair)
- Captures timestamp and device information

### 2. Format Validation
- Validates ID format (Expected: A followed by 3 digits, e.g., A101)
- Checks for proper length and structure
- Rejects malformed IDs

### 3. Database Validation
- Cross-references student ID against database
- Verifies student exists in system
- Checks student status (active/suspended)
- Returns student information (name, department, year)

### 4. Complete Verification Workflow
- Multi-step validation process
- Detailed logging of each verification step
- Success/failure tracking with reasons

## 🔧 Usage

### Basic Usage

```python
from id_card_validator import IDCardValidator

# Initialize validator
validator = IDCardValidator()

# Verify single ID card
result = validator.verify_id_card("A101", device_id="D1")

if result["status"] == "SUCCESS":
    print(f"Welcome, {result['student_info']['name']}!")
else:
    print(f"Access denied: {result['reason']}")
```

### Batch Validation

```python
# Verify multiple cards
qr_codes = ["A101", "A102", "A103"]
results = validator.batch_verify(qr_codes, device_id="D1")
```

### Get Statistics

```python
# Get validation summary
summary = validator.get_validation_summary()
print(f"Success Rate: {summary['success_rate']}")
```

### Save Logs

```python
# Export validation logs
validator.save_logs("validation_logs.json")
```

## 📊 Student Database

The system includes 20 pre-loaded students (A101-A120):
- 19 active students
- 1 suspended student (A108) - used for testing rejection scenarios

Each student record contains:
- Name
- Department (CSE, ECE, ME, IT)
- Year (2-4)
- Status (active/suspended)

## 🔍 Validation Steps

### Step 1: Scan QR Code
```
Input: QR data string
Output: Scan result with readability status
```

### Step 2: Format Check
```
Rules:
- Must be 4 characters long
- Must start with 'A'
- Followed by 3 digits
Examples:
  ✓ A101 (valid)
  ✓ A205 (valid)
  ✗ B101 (invalid prefix)
  ✗ A1 (too short)
  ✗ A12B (non-numeric)
```

### Step 3: Database Validation
```
Checks:
1. Student ID exists in database
2. Student status is "active"

Returns:
- Student information if valid
- Rejection reason if invalid
```

## 📤 Output Format

### Success Response
```json
{
  "timestamp": "2026-01-16T14:30:00",
  "device_id": "D1",
  "qr_data": "A101",
  "status": "SUCCESS",
  "student_id": "A101",
  "student_info": {
    "name": "Alice Johnson",
    "department": "CSE",
    "year": 3,
    "status": "active"
  },
  "steps": [...]
}
```

### Failure Response
```json
{
  "timestamp": "2026-01-16T14:30:00",
  "device_id": "D1",
  "qr_data": "A999",
  "status": "FAILED",
  "reason": "ID not found in database",
  "steps": [...]
}
```

## 🧪 Testing

Run the demo:
```bash
python id_card_validator.py
```

Run test suite:
```bash
python test_id_card.py
```

## 🔗 Integration with Anomaly Detector

The ID card validation integrates with the anomaly detection system:
- QR validation results feed into multi-factor verification
- Failed validations contribute to anomaly scoring
- Student status checks prevent suspended accounts from accessing system

## 🎯 Hackathon Demo Flow

1. **Show QR scanning** - Demonstrate card scan simulation
2. **Valid student** - Show successful validation (A101)
3. **Suspended student** - Show rejection (A108)
4. **Invalid format** - Show format validation (B101)
5. **Batch processing** - Show multiple validations
6. **Statistics** - Display success rates

## 🚀 Next Steps

- ✅ ID Card validation (completed)
- 🔄 Fingerprint biometric module (next)
- 🔄 Multi-factor integration
- 🔄 Real-time verification workflow

## 💡 Key Features for Presentation

✅ **Simple & Clear** - No complex dependencies  
✅ **Real-world scenarios** - Handles edge cases  
✅ **Hackathon-friendly** - Easy to demo  
✅ **JSON output** - Integrates with other modules  
✅ **Comprehensive logging** - Full audit trail  

---

**Module Status:** ✅ Production Ready  
**Integration Status:** ✅ Ready for fingerprint module  
**Demo Status:** ✅ Presentation ready
