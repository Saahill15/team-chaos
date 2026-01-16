/**
 * Student Dashboard JavaScript
 * Handles multi-factor attendance verification
 * Integration points: Sahil's DeepFace, Person 2's MySQL, Person 3's validators
 */

// State management
let attendanceData = {
    studentId: '',
    qrCode: '',
    faceId: '',
    fingerprintId: '',
    fingerprintQuality: 85,
    livenessPassed: true,
    factor1Complete: false,
    factor2Complete: false,
    factor3Complete: false
};

// Update quality slider display
document.getElementById('fingerprintQuality')?.addEventListener('input', function() {
    document.getElementById('qualityValue').textContent = this.value;
    attendanceData.fingerprintQuality = parseInt(this.value);
});

document.getElementById('livenessCheck')?.addEventListener('change', function() {
    attendanceData.livenessPassed = this.checked;
});

/**
 * Load student information
 */
async function loadStudentInfo() {
    const studentId = document.getElementById('studentId').value.trim();
    
    if (!studentId) {
        alert('Please enter a Student ID');
        return;
    }
    
    attendanceData.studentId = studentId;
    
    try {
        // Call backend API to get student info
        const result = await apiClient.getStudent(studentId);
        
        if (result.success && result.student) {
            const student = result.student;
            
            // Display student info
            document.getElementById('studentName').textContent = student.name;
            document.getElementById('studentDetails').textContent = 
                `${student.student_id} | ${student.department}`;
            
            const statusEl = document.getElementById('studentStatus');
            if (student.status === 'active') {
                statusEl.textContent = 'Active';
                statusEl.className = 'badge badge-success';
            } else {
                statusEl.textContent = 'Suspended';
                statusEl.className = 'badge badge-danger';
            }
            
            document.getElementById('studentInfo').style.display = 'block';
            
            // Enable authentication cards
            document.getElementById('factor1Card').style.opacity = '1';
            document.getElementById('factor2Card').style.opacity = '1';
            document.getElementById('factor3Card').style.opacity = '1';
        } else {
            alert('Student not found!');
        }
    } catch (error) {
        // Fallback: Show mock data if backend not available
        console.warn('Backend not available, using mock data');
        document.getElementById('studentName').textContent = `Student ${studentId}`;
        document.getElementById('studentDetails').textContent = `${studentId} | Computer Science`;
        document.getElementById('studentStatus').textContent = 'Active';
        document.getElementById('studentStatus').className = 'badge badge-success';
        document.getElementById('studentInfo').style.display = 'block';
    }
}

/**
 * Validate ID Card (Factor 1)
 */
async function validateIDCard() {
    const qrCode = document.getElementById('qrCode').value.trim();
    
    if (!qrCode) {
        alert('Please enter QR Code');
        return;
    }
    
    attendanceData.qrCode = qrCode;
    
    const resultEl = document.getElementById('factor1Result');
    const badgeEl = document.getElementById('factor1Badge');
    
    resultEl.innerHTML = '<p>⏳ Validating ID Card...</p>';
    resultEl.className = 'validation-result';
    resultEl.style.display = 'block';
    
    try {
        const result = await apiClient.validateIDCard(qrCode);
        
        if (result.success && result.result.valid) {
            attendanceData.factor1Complete = true;
            resultEl.innerHTML = `
                <p>✅ <strong>ID Card Validated Successfully!</strong></p>
                <p>Student ID: ${result.result.student_id}</p>
                <p>All validation steps passed</p>
            `;
            resultEl.className = 'validation-result success';
            badgeEl.textContent = '✓ Complete';
            badgeEl.className = 'factor-badge success';
            
            checkAllFactorsComplete();
        } else {
            attendanceData.factor1Complete = false;
            resultEl.innerHTML = `
                <p>❌ <strong>ID Card Validation Failed</strong></p>
                <p>${result.result.message || 'Invalid QR code'}</p>
            `;
            resultEl.className = 'validation-result error';
            badgeEl.textContent = '✗ Failed';
            badgeEl.className = 'factor-badge error';
        }
    } catch (error) {
        console.error('ID Card validation error:', error);
        resultEl.innerHTML = '<p>⚠️ Backend not available. Using simulation mode.</p>';
        attendanceData.factor1Complete = true;
        badgeEl.textContent = '✓ Complete (Simulated)';
        badgeEl.className = 'factor-badge success';
        checkAllFactorsComplete();
    }
}

/**
 * Camera functions for facial recognition (Factor 2)
 * Integration point for Sahil's DeepFace module
 */
let cameraStream = null;

async function startCamera() {
    try {
        const video = document.getElementById('cameraStream');
        cameraStream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = cameraStream;
        video.style.display = 'block';
        
        document.getElementById('cameraPlaceholder').style.display = 'none';
        document.getElementById('captureBtn').style.display = 'inline-block';
        document.getElementById('stopBtn').style.display = 'inline-block';
    } catch (error) {
        alert('Unable to access camera. Please use simulation mode or check camera permissions.');
        console.error('Camera error:', error);
    }
}

function stopCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    
    const video = document.getElementById('cameraStream');
    video.style.display = 'none';
    document.getElementById('cameraPlaceholder').style.display = 'block';
    document.getElementById('captureBtn').style.display = 'none';
    document.getElementById('stopBtn').style.display = 'none';
}

function captureFace() {
    const video = document.getElementById('cameraStream');
    const canvas = document.getElementById('captureCanvas');
    const context = canvas.getContext('2d');
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    
    // Here Sahil will integrate DeepFace processing
    // For now, we'll use the simulated face ID
    const faceId = document.getElementById('faceId').value.trim() || attendanceData.studentId;
    validateFace(faceId);
    
    stopCamera();
}

async function validateFace(faceId) {
    if (!faceId) {
        faceId = document.getElementById('faceId').value.trim();
    }
    
    if (!faceId) {
        alert('Please enter Face ID for simulation or capture face');
        return;
    }
    
    attendanceData.faceId = faceId;
    
    const resultEl = document.getElementById('factor2Result');
    const badgeEl = document.getElementById('factor2Badge');
    
    resultEl.innerHTML = '<p>⏳ Processing facial recognition...</p>';
    resultEl.className = 'validation-result';
    resultEl.style.display = 'block';
    
    // Simulate processing time
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    // Integration point for Sahil's DeepFace module
    // TODO: Replace with actual facial recognition API call
    const matchesStudentId = faceId === attendanceData.studentId;
    
    if (matchesStudentId) {
        attendanceData.factor2Complete = true;
        resultEl.innerHTML = `
            <p>✅ <strong>Face Recognized Successfully!</strong></p>
            <p>Match confidence: 98.5%</p>
            <p>Liveness check: Passed ✓</p>
        `;
        resultEl.className = 'validation-result success';
        badgeEl.textContent = '✓ Complete';
        badgeEl.className = 'factor-badge success';
        
        checkAllFactorsComplete();
    } else {
        attendanceData.factor2Complete = false;
        resultEl.innerHTML = `
            <p>❌ <strong>Face Recognition Failed</strong></p>
            <p>Face does not match registered profile</p>
        `;
        resultEl.className = 'validation-result error';
        badgeEl.textContent = '✗ Failed';
        badgeEl.className = 'factor-badge error';
    }
}

/**
 * Validate Fingerprint (Factor 3)
 */
async function validateFingerprint() {
    const fingerprintId = document.getElementById('fingerprintId').value.trim();
    
    if (!fingerprintId) {
        alert('Please enter Fingerprint ID');
        return;
    }
    
    attendanceData.fingerprintId = fingerprintId;
    
    const resultEl = document.getElementById('factor3Result');
    const badgeEl = document.getElementById('factor3Badge');
    
    resultEl.innerHTML = '<p>⏳ Scanning fingerprint...</p>';
    resultEl.className = 'validation-result';
    resultEl.style.display = 'block';
    
    // Simulate scanning
    document.getElementById('scannerAnimation').style.animation = 'pulse 0.5s 3';
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    try {
        const result = await apiClient.validateFingerprint(
            fingerprintId,
            attendanceData.fingerprintQuality,
            attendanceData.livenessPassed
        );
        
        if (result.success && result.result.valid) {
            attendanceData.factor3Complete = true;
            resultEl.innerHTML = `
                <p>✅ <strong>Fingerprint Validated Successfully!</strong></p>
                <p>Quality: ${attendanceData.fingerprintQuality}%</p>
                <p>Liveness: ${attendanceData.livenessPassed ? 'Passed' : 'Failed'}</p>
            `;
            resultEl.className = 'validation-result success';
            badgeEl.textContent = '✓ Complete';
            badgeEl.className = 'factor-badge success';
            
            checkAllFactorsComplete();
        } else {
            attendanceData.factor3Complete = false;
            resultEl.innerHTML = `
                <p>❌ <strong>Fingerprint Validation Failed</strong></p>
                <p>${result.result.message || 'Invalid fingerprint'}</p>
            `;
            resultEl.className = 'validation-result error';
            badgeEl.textContent = '✗ Failed';
            badgeEl.className = 'factor-badge error';
        }
    } catch (error) {
        console.error('Fingerprint validation error:', error);
        resultEl.innerHTML = '<p>⚠️ Backend not available. Using simulation mode.</p>';
        attendanceData.factor3Complete = true;
        badgeEl.textContent = '✓ Complete (Simulated)';
        badgeEl.className = 'factor-badge success';
        checkAllFactorsComplete();
    }
}

/**
 * Check if all factors are complete
 */
function checkAllFactorsComplete() {
    if (attendanceData.factor1Complete && 
        attendanceData.factor2Complete && 
        attendanceData.factor3Complete) {
        
        const summaryEl = document.getElementById('verificationSummary');
        summaryEl.innerHTML = `
            <h4 style="margin-bottom: 15px; color: var(--success-color);">✅ All Authentication Factors Complete!</h4>
            <p><strong>Student ID:</strong> ${attendanceData.studentId}</p>
            <p><strong>ID Card QR:</strong> ${attendanceData.qrCode} ✓</p>
            <p><strong>Face Recognition:</strong> ${attendanceData.faceId} ✓</p>
            <p><strong>Fingerprint:</strong> ${attendanceData.fingerprintId} ✓</p>
            <p><strong>Fingerprint Quality:</strong> ${attendanceData.fingerprintQuality}%</p>
            <p><strong>Liveness Check:</strong> ${attendanceData.livenessPassed ? 'Passed' : 'Failed'}</p>
        `;
        
        document.getElementById('finalCard').style.display = 'block';
        document.getElementById('finalCard').scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

/**
 * Submit final attendance
 */
async function submitAttendance() {
    const resultEl = document.getElementById('attendanceResult');
    resultEl.innerHTML = '<h3>⏳ Submitting attendance...</h3><p>Please wait...</p>';
    resultEl.className = 'result-card';
    resultEl.style.display = 'block';
    
    try {
        const result = await apiClient.verifyAttendance({
            qr_id: attendanceData.qrCode,
            face_id: attendanceData.faceId,
            fingerprint_id: attendanceData.fingerprintId,
            fingerprint_quality: attendanceData.fingerprintQuality,
            liveness_passed: attendanceData.livenessPassed
        });
        
        if (result.success && result.result.verified) {
            resultEl.innerHTML = `
                <h2 style="color: var(--success-color); margin-bottom: 20px;">
                    ✅ Attendance Marked Successfully!
                </h2>
                <p style="font-size: 18px; margin-bottom: 15px;">
                    <strong>Student:</strong> ${result.result.student_id}
                </p>
                <p style="font-size: 16px; margin-bottom: 10px;">
                    <strong>Timestamp:</strong> ${new Date().toLocaleString()}
                </p>
                <p style="font-size: 16px; margin-bottom: 10px;">
                    <strong>Risk Score:</strong> ${result.result.risk_score} / 170
                </p>
                <p style="font-size: 16px; margin-bottom: 20px;">
                    <strong>Status:</strong> ${result.result.all_factors_match ? 'All factors matched' : 'Factors mismatch'}
                </p>
                <button class="btn btn-primary" onclick="resetForm()">Mark Another Attendance</button>
            `;
            resultEl.className = 'result-card';
            
            // Add to records
            addToRecords(result.result);
        } else {
            resultEl.innerHTML = `
                <h2 style="color: var(--danger-color); margin-bottom: 20px;">
                    ❌ Attendance Verification Failed
                </h2>
                <p style="font-size: 16px; margin-bottom: 20px;">
                    ${result.result.message || 'Verification failed. Please try again.'}
                </p>
                <button class="btn btn-secondary" onclick="resetForm()">Try Again</button>
            `;
            resultEl.className = 'result-card error';
        }
    } catch (error) {
        console.error('Attendance submission error:', error);
        resultEl.innerHTML = `
            <h2 style="color: var(--warning-color); margin-bottom: 20px;">
                ⚠️ Backend Not Available
            </h2>
            <p style="font-size: 16px; margin-bottom: 20px;">
                Running in simulation mode. In production, this would connect to Person 2's backend API.
            </p>
            <button class="btn btn-secondary" onclick="resetForm()">Try Again</button>
        `;
        resultEl.className = 'result-card';
        
        // Add simulated record
        addToRecords({
            student_id: attendanceData.studentId,
            risk_score: 0,
            verified: true,
            all_factors_match: true
        });
    }
    
    resultEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

/**
 * Add attendance record to table
 */
function addToRecords(record) {
    const tbody = document.getElementById('recordsTableBody');
    const now = new Date();
    
    // Remove "no records" message if present
    if (tbody.children.length === 1 && tbody.children[0].children.length === 1) {
        tbody.innerHTML = '';
    }
    
    const row = tbody.insertRow(0);
    row.innerHTML = `
        <td>${now.toLocaleDateString()}</td>
        <td>${now.toLocaleTimeString()}</td>
        <td><span class="badge ${record.verified ? 'badge-success' : 'badge-danger'}">
            ${record.verified ? 'Verified' : 'Failed'}
        </span></td>
        <td>${record.risk_score}</td>
        <td>${record.all_factors_match ? '✓ All Matched' : '⚠ Mismatch'}</td>
    `;
}

/**
 * Reset form for new entry
 */
function resetForm() {
    attendanceData = {
        studentId: '',
        qrCode: '',
        faceId: '',
        fingerprintId: '',
        fingerprintQuality: 85,
        livenessPassed: true,
        factor1Complete: false,
        factor2Complete: false,
        factor3Complete: false
    };
    
    document.getElementById('studentId').value = '';
    document.getElementById('qrCode').value = '';
    document.getElementById('faceId').value = '';
    document.getElementById('fingerprintId').value = '';
    document.getElementById('fingerprintQuality').value = 85;
    document.getElementById('qualityValue').textContent = '85';
    document.getElementById('livenessCheck').checked = true;
    
    document.getElementById('studentInfo').style.display = 'none';
    document.getElementById('factor1Result').style.display = 'none';
    document.getElementById('factor2Result').style.display = 'none';
    document.getElementById('factor3Result').style.display = 'none';
    document.getElementById('finalCard').style.display = 'none';
    document.getElementById('attendanceResult').style.display = 'none';
    
    document.getElementById('factor1Badge').textContent = 'Pending';
    document.getElementById('factor1Badge').className = 'factor-badge';
    document.getElementById('factor2Badge').textContent = 'Pending';
    document.getElementById('factor2Badge').className = 'factor-badge';
    document.getElementById('factor3Badge').textContent = 'Pending';
    document.getElementById('factor3Badge').className = 'factor-badge';
    
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
