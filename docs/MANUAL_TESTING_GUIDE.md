# Manual Testing Guide for ID Card Validator

## 🎮 OPTION 1: Interactive PowerShell Tester (No Python Needed!)

Run this now in your terminal:
```powershell
.\manual_tester.ps1
```

This will start an interactive session where you can:
- Type any student ID (e.g., A101, A108, A999)
- See real-time validation steps
- Test different scenarios
- Type `list` to see all students
- Type `quit` to exit

---

## 🐍 OPTION 2: Python Manual Testing (Once Python is Installed)

### Quick Single Test
```python
from id_card_validator import IDCardValidator

validator = IDCardValidator()
result = validator.verify_id_card("A101", device_id="D1")
print(result)
```

### Interactive Python Session
```bash
# Start Python interactive mode
python

# Then run these commands:
>>> from id_card_validator import IDCardValidator
>>> validator = IDCardValidator()

# Test valid student
>>> result = validator.verify_id_card("A101", "D1")
>>> print(f"Status: {result['status']}")
>>> if result['status'] == 'SUCCESS':
...     print(f"Welcome, {result['student_info']['name']}!")

# Test suspended student
>>> validator.verify_id_card("A108", "D1")

# Test invalid format
>>> validator.verify_id_card("B101", "D1")

# Test non-existent ID
>>> validator.verify_id_card("A999", "D1")

# See statistics
>>> validator.get_validation_summary()

# Exit Python
>>> exit()
```

---

## 🧪 Test Scenarios to Try

### ✅ Valid Students (Should Pass)
```
A101 - Alice Johnson
A102 - Bob Smith
A105 - Eve Taylor
A110 - Jack Wilson
A120 - Tina Scott
```

### ❌ Invalid Scenarios (Should Fail)

**Suspended Student:**
```
A108 - Should fail with "Student status: suspended"
```

**Non-Existent IDs:**
```
A999 - Not in database
A200 - Not in database
A500 - Not in database
```

**Invalid Formats:**
```
B101 - Wrong prefix (must be 'A')
A1   - Too short
A12  - Too short
A1234 - Too long
123  - No letter prefix
A12B - Non-numeric suffix
(empty) - Empty string
```

**Edge Cases:**
```
a101 - Lowercase (case-sensitive)
A 101 - Space in ID
A101  - Trailing space
 A101 - Leading space
```

---

## 📊 Manual Batch Testing

### Python Command:
```python
from id_card_validator import IDCardValidator

validator = IDCardValidator()

# Test multiple IDs
test_ids = ["A101", "A102", "A108", "A999", "B101"]
results = validator.batch_verify(test_ids, device_id="D1")

# Show summary
summary = validator.get_validation_summary()
print(f"Success Rate: {summary['success_rate']}")

# Save logs
validator.save_logs("my_test_logs.json")
```

---

## 🔍 Step-by-Step Validation Process

When you test any ID, watch for these 4 steps:

1. **QR Code Scan** - Simulates reading the card
2. **Format Check** - Validates: A + 3 digits
3. **Database Lookup** - Finds student in system
4. **Status Verification** - Checks if student is active

Each step must pass for SUCCESS!

---

## 💡 Testing Tips

### Start Simple
1. Test A101 (guaranteed success)
2. Test A108 (guaranteed failure - suspended)
3. Test A999 (not found)

### Test Categories
- Test 3 valid students
- Test 1 suspended student
- Test 2 non-existent IDs
- Test 3 invalid formats

### Watch the Steps
Each validation shows which step failed and why!

---

## 🎯 Quick Commands Reference

### PowerShell Interactive Tester:
```powershell
.\manual_tester.ps1
# Then type: A101, A108, A999, etc.
# Type 'list' to see all students
# Type 'quit' to exit
```

### Python Direct Test:
```bash
python -c "from id_card_validator import IDCardValidator; v=IDCardValidator(); print(v.verify_id_card('A101', 'D1'))"
```

### Run Demo:
```bash
python id_card_validator.py
```

### Run Test Suite:
```bash
python test_id_card.py
```

### Run Comprehensive Tests:
```bash
python test_id_card_comprehensive.py
```

---

## 📝 What to Look For

### Success Response Should Show:
- ✅ Status: SUCCESS
- Student ID
- Student name
- Department & year
- Timestamp
- Device ID
- All 4 validation steps passed

### Failure Response Should Show:
- ❌ Status: FAILED
- Specific failure reason
- Which validation step failed
- QR code that was tested

---

## 🚀 Try It Now!

**Run the PowerShell tester right now:**
```powershell
.\manual_tester.ps1
```

It's interactive and shows you exactly what the Python code does!
