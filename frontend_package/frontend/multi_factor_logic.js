// Multi-Factor Verification Logic
// Team Chaos - Attendance System

const students = {
    "A101": {name: "Alice Johnson", department: "CSE", year: 3, status: "active"},
    "A102": {name: "Bob Smith", department: "CSE", year: 3, status: "active"},
    "A103": {name: "Charlie Brown", department: "ECE", year: 2, status: "active"},
    "A104": {name: "Diana Prince", department: "CSE", year: 4, status: "active"},
    "A105": {name: "Eve Taylor", department: "ME", year: 3, status: "active"},
    "A106": {name: "Frank Miller", department: "CSE", year: 2, status: "active"},
    "A107": {name: "Grace Lee", department: "CSE", year: 3, status: "active"},
    "A108": {name: "Henry Davis", department: "IT", year: 4, status: "suspended"},
    "A109": {name: "Ivy Chen", department: "CSE", year: 2, status: "active"},
    "A110": {name: "Jack Wilson", department: "CSE", year: 3, status: "active"},
    "A111": {name: "Kate Moore", department: "ECE", year: 3, status: "active"},
    "A112": {name: "Leo Anderson", department: "CSE", year: 4, status: "active"},
    "A113": {name: "Maya Patel", department: "CSE", year: 2, status: "active"},
    "A114": {name: "Noah White", department: "ME", year: 3, status: "active"},
    "A115": {name: "Olivia Black", department: "CSE", year: 3, status: "active"},
    "A116": {name: "Paul Green", department: "IT", year: 2, status: "active"},
    "A117": {name: "Quinn Harris", department: "CSE", year: 4, status: "active"},
    "A118": {name: "Rachel King", department: "CSE", year: 3, status: "active"},
    "A119": {name: "Sam Turner", department: "ECE", year: 2, status: "active"},
    "A120": {name: "Tina Scott", department: "CSE", year: 3, status: "active"}
};

function simulateQualityScore(studentId, isGoodScan) {
    if (!isGoodScan) return 45;
    let hash = 0;
    for (let i = 0; i < studentId.length; i++) {
        hash = ((hash << 5) - hash) + studentId.charCodeAt(i);
    }
    return 70 + (Math.abs(hash) % 30);
}

function simulateMatchScore(studentId, enrolled) {
    if (studentId === enrolled) {
        let hash = 0;
        for (let i = 0; i < studentId.length; i++) {
            hash = ((hash << 5) - hash) + studentId.charCodeAt(i);
        }
        return 95 + (Math.abs(hash) % 5);
    }
    return 15 + (Math.abs(studentId.charCodeAt(0) - enrolled.charCodeAt(0)) % 20);
}

function validateFaceRecognition(faceId) {
    if (!faceId || faceId === "unknown") {
        return {
            valid: false,
            reason: "Face not recognized",
            confidence: 0
        };
    }
    
    if (!students.hasOwnProperty(faceId)) {
        return {
            valid: false,
            reason: "Face ID not in database",
            confidence: 50
        };
    }
    
    let hash = 0;
    for (let i = 0; i < faceId.length; i++) {
        hash = ((hash << 5) - hash) + faceId.charCodeAt(i);
    }
    const confidence = 85 + (Math.abs(hash) % 15);
    
    return {
        valid: true,
        reason: "Face recognized successfully",
        confidence: confidence,
        student: students[faceId].name
    };
}

function validateIDCard(qrId) {
    // Format check
    if (!/^A\d{3}$/.test(qrId)) {
        return {
            valid: false,
            reason: "Invalid ID format",
            status: "FAILED"
        };
    }
    
    // Database check
    if (!students.hasOwnProperty(qrId)) {
        return {
            valid: false,
            reason: "ID not found in database",
            status: "FAILED"
        };
    }
    
    const student = students[qrId];
    
    // Status check
    if (student.status !== "active") {
        return {
            valid: false,
            reason: `Student status: ${student.status}`,
            status: "FAILED",
            student_info: student
        };
    }
    
    return {
        valid: true,
        reason: "ID card validated successfully",
        status: "SUCCESS",
        student_info: student
    };
}

function validateFingerprint(fingerprintId, fpQuality, livenessCheck) {
    let steps = [];
    
    // Step 1: Quality Check
    const qualityScore = simulateQualityScore(fingerprintId, fpQuality === 'good');
    const qualityPass = qualityScore >= 60;
    
    if (!qualityPass) {
        return {
            valid: false,
            reason: "Poor fingerprint quality",
            final_result: "DENIED",
            steps: [{name: "Quality Check", status: "FAIL", quality_score: qualityScore}]
        };
    }
    
    steps.push({name: "Quality Check", status: "PASS", quality_score: qualityScore});
    steps.push({name: "Template Extraction", status: "PASS"});
    
    // Step 3: Database Matching
    if (!students.hasOwnProperty(fingerprintId)) {
        steps.push({name: "Template Matching", status: "FAIL"});
        return {
            valid: false,
            reason: "Student not enrolled in biometric system",
            final_result: "DENIED",
            steps: steps
        };
    }
    
    const matchScore = simulateMatchScore(fingerprintId, fingerprintId);
    const matchPass = matchScore >= 85;
    steps.push({name: "Template Matching", status: matchPass ? "PASS" : "FAIL", match_score: matchScore});
    
    if (!matchPass) {
        return {
            valid: false,
            reason: "Fingerprint does not match",
            final_result: "DENIED",
            steps: steps
        };
    }
    
    // Step 4: Liveness Detection
    steps.push({name: "Liveness Detection", status: livenessCheck ? "PASS" : "FAIL"});
    
    if (!livenessCheck) {
        return {
            valid: false,
            reason: "Liveness check failed - Spoof attempt",
            final_result: "DENIED",
            steps: steps
        };
    }
    
    // Step 5: Account Status
    const student = students[fingerprintId];
    const statusValid = student.status === "active";
    steps.push({name: "Account Status Check", status: statusValid ? "PASS" : "FAIL"});
    
    if (!statusValid) {
        return {
            valid: false,
            reason: `Account is ${student.status} - Attendance denied`,
            final_result: "DENIED",
            steps: steps
        };
    }
    
    return {
        valid: true,
        reason: "Fingerprint successfully verified",
        final_result: "VERIFIED",
        steps: steps
    };
}

function checkIdentityConsistency(qrId, faceId, fingerprintId) {
    const ids = [qrId, faceId, fingerprintId];
    const uniqueIds = new Set(ids);
    
    if (uniqueIds.size === 1) {
        return {
            consistent: true,
            reason: "All identity factors match",
            matched_id: qrId
        };
    }
    
    let mismatches = [];
    if (qrId !== faceId) {
        mismatches.push(`ID Card (${qrId}) ≠ Face (${faceId})`);
    }
    if (qrId !== fingerprintId) {
        mismatches.push(`ID Card (${qrId}) ≠ Fingerprint (${fingerprintId})`);
    }
    if (faceId !== fingerprintId) {
        mismatches.push(`Face (${faceId}) ≠ Fingerprint (${fingerprintId})`);
    }
    
    return {
        consistent: false,
        reason: "Identity mismatch: " + mismatches.join("; "),
        qr_id: qrId,
        face_id: faceId,
        fingerprint_id: fingerprintId
    };
}

function verifyAttendance() {
    const faceId = document.getElementById('faceId').value.trim();
    const qrId = document.getElementById('qrId').value.trim();
    const fingerprintId = document.getElementById('fingerprintId').value.trim();
    const fpQuality = document.getElementById('fpQuality').value;
    const livenessCheck = document.getElementById('livenessCheck').checked;
    
    if (!faceId || !qrId || !fingerprintId) {
        alert('Please enter all required fields');
        return;
    }
    
    // Hide placeholder, show results
    document.getElementById('placeholderText').style.display = 'none';
    document.getElementById('resultSection').classList.add('show');
    
    let riskScore = 0;
    let anomalies = [];
    
    // Validate each factor in order: ID Card, Face, Fingerprint
    const idResult = validateIDCard(qrId);
    const faceResult = validateFaceRecognition(faceId);
    const fingerprintResult = validateFingerprint(fingerprintId, fpQuality, livenessCheck);
    
    // Check identity consistency (ID Card first)
    const identityCheck = checkIdentityConsistency(qrId, faceId, fingerprintId);
    
    // Calculate risk score and anomalies
    if (!idResult.valid) {
        riskScore += 30;
        anomalies.push("ID card validation failed");
    }
    
    if (!faceResult.valid) {
        riskScore += 30;
        anomalies.push("Face recognition failed");
    }
    
    if (!fingerprintResult.valid) {
        riskScore += 30;
        anomalies.push("Fingerprint validation failed");
    }
    
    if (!identityCheck.consistent) {
        riskScore += 40;
        anomalies.push("Identity mismatch detected");
    }
    
    // Check account status (use QR ID as primary since it's first factor)
    let studentInfo = null;
    if (identityCheck.consistent && students.hasOwnProperty(qrId)) {
        studentInfo = students[qrId];
        if (studentInfo.status !== "active") {
            riskScore += 50;
            anomalies.push("Account suspended");
        }
    }
    
    // Make final decision
    let decision, decisionClass, reason;
    
    if (!identityCheck.consistent) {
        decision = "DENIED";
        decisionClass = "denied";
        reason = "Identity mismatch - Possible impersonation attempt";
    } else if (studentInfo && studentInfo.status !== "active") {
        decision = "DENIED";
        decisionClass = "denied";
        reason = "Student account is suspended - Attendance not allowed";
    } else if (faceResult.valid && idResult.valid && fingerprintResult.valid) {
        if (riskScore === 0) {
            decision = "APPROVED";
            decisionClass = "approved";
            reason = "All verification factors passed - Attendance approved";
        } else {
            decision = "APPROVED WITH WARNING";
            decisionClass = "warning";
            reason = `Attendance approved but with risk score: ${riskScore}`;
        }
    } else {
        decision = "DENIED";
        decisionClass = "denied";
        
        let failedFactors = [];
        if (!faceResult.valid) failedFactors.push("Face Recognition");
        if (!idResult.valid) failedFactors.push("ID Card");
        if (!fingerprintResult.valid) failedFactors.push("Fingerprint");
        
        reason = `Failed verification factors: ${failedFactors.join(", ")}`;
    }
    
    // Display results
    displayResults(decision, decisionClass, reason, riskScore, identityCheck, studentInfo, 
                   faceResult, idResult, fingerprintResult, anomalies);
}

function displayResults(decision, decisionClass, reason, riskScore, identityCheck, studentInfo,
                       faceResult, idResult, fingerprintResult, anomalies) {
    // Decision box
    const decisionBox = document.getElementById('decisionBox');
    decisionBox.className = `decision-box ${decisionClass}`;
    decisionBox.innerHTML = `
        ${decision === "APPROVED" ? "✅" : decision === "DENIED" ? "❌" : "⚠️"} ${decision}
        <div style="font-size: 0.7em; margin-top: 10px; font-weight: normal;">${reason}</div>
    `;
    
    // Info cards
    document.getElementById('riskScore').textContent = riskScore;
    document.getElementById('riskScore').style.color = riskScore === 0 ? '#27ae60' : riskScore <= 50 ? '#f39c12' : '#e74c3c';
    
    document.getElementById('identityCheck').textContent = identityCheck.consistent ? "✓ Matched" : "✗ Mismatch";
    document.getElementById('identityCheck').style.color = identityCheck.consistent ? '#27ae60' : '#e74c3c';
    
    if (studentInfo) {
        document.getElementById('studentName').textContent = studentInfo.name;
        document.getElementById('accountStatus').textContent = studentInfo.status.toUpperCase();
        document.getElementById('accountStatus').style.color = studentInfo.status === 'active' ? '#27ae60' : '#e74c3c';
    } else {
        document.getElementById('studentName').textContent = "Unknown";
        document.getElementById('accountStatus').textContent = "N/A";
    }
    
    // Validation results (reorder to match new sequence)
    const validationHTML = `
        <div class="validation-factor ${idResult.valid ? 'pass' : 'fail'}">
            <div class="factor-header">
                <span class="factor-name">🎓 Factor 1: ID Card</span>
                <span class="factor-status">${idResult.valid ? '✅ PASS' : '❌ FAIL'}</span>
            </div>
            <div class="factor-message">${idResult.reason}</div>
        </div>
        <div class="validation-factor ${faceResult.valid ? 'pass' : 'fail'}">
            <div class="factor-header">
                <span class="factor-name">👤 Factor 2: Face Recognition</span>
                <span class="factor-status">${faceResult.valid ? '✅ PASS' : '❌ FAIL'}</span>
            </div>
            <div class="factor-message">${faceResult.reason}</div>
            ${faceResult.valid ? `<div class="factor-detail">Confidence: ${faceResult.confidence}%</div>` : ''}
        </div>
        <div class="validation-factor ${fingerprintResult.valid ? 'pass' : 'fail'}">
            <div class="factor-header">
                <span class="factor-name">👆 Factor 3: Fingerprint</span>
                <span class="factor-status">${fingerprintResult.valid ? '✅ PASS' : '❌ FAIL'}</span>
            </div>
            <div class="factor-message">${fingerprintResult.reason}</div>
            ${fingerprintResult.steps ? `<div style="margin-top: 8px; font-size: 0.9em;">
                ${fingerprintResult.steps.map(s => `${s.name}: ${s.status}`).join(' → ')}
            </div>` : ''}
        </div>
    `;
    
    document.getElementById('validationResults').innerHTML = validationHTML;
    
    // Anomalies
    if (anomalies.length > 0) {
        document.getElementById('anomalySection').style.display = 'block';
        document.getElementById('anomalyList').innerHTML = anomalies.map(a => 
            `<div class="anomaly-item">⚠️ ${a}</div>`
        ).join('');
    } else {
        document.getElementById('anomalySection').style.display = 'none';
    }
}

function quickTest(scenario) {
    switch(scenario) {
        case 'perfect':
            document.getElementById('faceId').value = 'A101';
            document.getElementById('qrId').value = 'A101';
            document.getElementById('fingerprintId').value = 'A101';
            document.getElementById('fpQuality').value = 'good';
            document.getElementById('livenessCheck').checked = true;
            break;
            
        case 'mismatch':
            document.getElementById('faceId').value = 'A101';
            document.getElementById('qrId').value = 'A102';
            document.getElementById('fingerprintId').value = 'A101';
            document.getElementById('fpQuality').value = 'good';
            document.getElementById('livenessCheck').checked = true;
            break;
            
        case 'suspended':
            document.getElementById('faceId').value = 'A108';
            document.getElementById('qrId').value = 'A108';
            document.getElementById('fingerprintId').value = 'A108';
            document.getElementById('fpQuality').value = 'good';
            document.getElementById('livenessCheck').checked = true;
            break;
            
        case 'poor_fp':
            document.getElementById('faceId').value = 'A105';
            document.getElementById('qrId').value = 'A105';
            document.getElementById('fingerprintId').value = 'A105';
            document.getElementById('fpQuality').value = 'poor';
            document.getElementById('livenessCheck').checked = true;
            break;
            
        case 'spoof':
            document.getElementById('faceId').value = 'A110';
            document.getElementById('qrId').value = 'A110';
            document.getElementById('fingerprintId').value = 'A110';
            document.getElementById('fpQuality').value = 'good';
            document.getElementById('livenessCheck').checked = false;
            break;
            
        case 'not_enrolled':
            document.getElementById('faceId').value = 'A999';
            document.getElementById('qrId').value = 'A999';
            document.getElementById('fingerprintId').value = 'A999';
            document.getElementById('fpQuality').value = 'good';
            document.getElementById('livenessCheck').checked = true;
            break;
    }
    
    verifyAttendance();
}
