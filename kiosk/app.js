// ==========================================
// Zero-Trust Kiosk Application
// DUMB CLIENT - No Security Logic
// All verification happens on backend
// ==========================================

// ==========================================
// Configuration
// ==========================================

const API_BASE_URL = 'http://localhost:5000/api/kiosk';

// ==========================================
// State Management (Minimal)
// ==========================================

let sessionState = {
    session_token: null,  // Session token from backend
    current_step: 'welcome'  // Current UI step
};

// ==========================================
// Camera Instance
// ==========================================

let camera = null;

// ==========================================
// Anti-Tamper Setup
// ==========================================

function setupAntiTamper() {
    // Disable right-click context menu
    document.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        return false;
    });

    // Disable common DevTools keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        // F12
        if (e.key === 'F12') {
            e.preventDefault();
            return false;
        }
        
        // Ctrl+Shift+I (DevTools)
        if (e.ctrlKey && e.shiftKey && e.key === 'I') {
            e.preventDefault();
            return false;
        }
        
        // Ctrl+Shift+J (Console)
        if (e.ctrlKey && e.shiftKey && e.key === 'J') {
            e.preventDefault();
            return false;
        }
        
        // Ctrl+U (View Source)
        if (e.ctrlKey && e.key === 'u') {
            e.preventDefault();
            return false;
        }
        
        // Ctrl+Shift+C (Inspect Element)
        if (e.ctrlKey && e.shiftKey && e.key === 'C') {
            e.preventDefault();
            return false;
        }
    });

    // Request fullscreen on load
    requestFullscreen();
}

function requestFullscreen() {
    const elem = document.documentElement;
    if (elem.requestFullscreen) {
        elem.requestFullscreen().catch(() => {
            // Fullscreen request denied - continue anyway
        });
    } else if (elem.webkitRequestFullscreen) {
        elem.webkitRequestFullscreen();
    } else if (elem.msRequestFullscreen) {
        elem.msRequestFullscreen();
    }
}

// ==========================================
// UI Management
// ==========================================

function showScreen(screenId) {
    // Hide all screens
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    
    // Show target screen
    const targetScreen = document.getElementById(screenId);
    if (targetScreen) {
        targetScreen.classList.add('active');
    }
    
    // Update state
    sessionState.current_step = screenId.replace('Screen', '');
}

function showLoading(message = 'Processing...') {
    const overlay = document.getElementById('loadingOverlay');
    const text = document.getElementById('loadingText');
    text.textContent = message;
    overlay.classList.add('show');
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    overlay.classList.remove('show');
}

function showStatus(elementId, message, type = 'info') {
    const statusEl = document.getElementById(elementId);
    statusEl.textContent = message;
    statusEl.className = `status-message show ${type}`;
}

function hideStatus(elementId) {
    const statusEl = document.getElementById(elementId);
    statusEl.classList.remove('show');
}

// ==========================================
// Step 1: QR Code Capture
// ==========================================

async function handleQRSubmit() {
    const qrInput = document.getElementById('qrInput');
    const qrValue = qrInput.value.trim();
    
    // Simple empty check (no validation logic)
    if (!qrValue) {
        showStatus('qrStatus', 'Please scan your QR code', 'error');
        return;
    }
    
    hideStatus('qrStatus');
    showLoading('Verifying QR code...');
    
    try {
        // Send QR value to backend
        // Backend decides if it's valid and returns session_token
        const response = await fetch(`${API_BASE_URL}/verify-qr`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                qr_code: qrValue
            })
        });
        
        const data = await response.json();
        hideLoading();
        
        // ZERO-TRUST: Frontend does NOT validate response
        // Simply follows backend instructions
        
        if (data.success && data.session_token) {
            // Store session token for subsequent requests
            sessionState.session_token = data.session_token;
            
            // Backend tells us which step to show next
            if (data.next_step === 'face') {
                showScreen('faceScreen');
                initializeFaceCapture();
            } else {
                showStatus('qrStatus', 'Unexpected response from server', 'error');
            }
        } else {
            // Backend rejected QR code
            showStatus('qrStatus', data.error || data.message || 'Invalid QR code', 'error');
            qrInput.value = '';
            qrInput.focus();
        }
    } catch (error) {
        hideLoading();
        showStatus('qrStatus', 'Connection error. Please try again.', 'error');
    }
}

// ==========================================
// Step 2: Face Capture
// ==========================================

async function initializeFaceCapture() {
    const videoElement = document.getElementById('faceVideo');
    
    try {
        showLoading('Initializing camera...');
        
        // Initialize camera (no face detection)
        camera = new CameraCapture();
        await camera.initialize(videoElement);
        
        hideLoading();
        showStatus('faceStatus', 'Camera ready - Position your face in the frame', 'info');
    } catch (error) {
        hideLoading();
        showStatus('faceStatus', error.message || 'Camera initialization failed', 'error');
    }
}

async function handleFaceCapture() {
    if (!camera || !camera.isActive()) {
        showStatus('faceStatus', 'Camera not initialized', 'error');
        return;
    }
    
    hideStatus('faceStatus');
    showLoading('Capturing face...');
    
    try {
        // Capture raw frame as Blob (no face detection)
        const faceBlob = await camera.captureFrame();
        
        // Convert blob to base64
        const reader = new FileReader();
        const base64Promise = new Promise((resolve) => {
            reader.onloadend = () => resolve(reader.result);
            reader.readAsDataURL(faceBlob);
        });
        const faceImage = await base64Promise;
        
        // Send raw frame to backend for verification
        const response = await fetch(`${API_BASE_URL}/verify-face`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${sessionState.session_token}`
            },
            body: JSON.stringify({
                face_image: faceImage
            })
        });
        
        const data = await response.json();
        hideLoading();
        
        // ZERO-TRUST: Follow backend instructions
        if (data.success && data.next_step === 'fingerprint') {
            // Backend approved face - move to fingerprint
            showScreen('fingerprintScreen');
            focusFingerprintInput();
        } else if (data.next_step === 'retry') {
            // Backend wants another attempt
            showStatus('faceStatus', data.message || 'Face not recognized. Try again.', 'error');
        } else {
            // Unexpected response
            showStatus('faceStatus', data.error || data.message || 'Verification failed', 'error');
        }
    } catch (error) {
        showStatus('faceStatus', 'Connection error. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

// ==========================================
// Step 3: Fingerprint Capture
// ==========================================

function focusFingerprintInput() {
    const fingerprintInput = document.getElementById('fingerprintInput');
    setTimeout(() => fingerprintInput.focus(), 300);
}

async function handleFingerprintSubmit() {
    const fingerprintInput = document.getElementById('fingerprintInput');
    const fingerprintValue = fingerprintInput.value.trim();
    
    // Simple empty check (no validation)
    if (!fingerprintValue) {
        showStatus('fingerprintStatus', 'Please provide fingerprint data', 'error');
        return;
    }
    
    hideStatus('fingerprintStatus');
    showLoading('Verifying fingerprint...');
    
    try {
        // Send raw fingerprint value to backend
        const response = await fetch(`${API_BASE_URL}/verify-fingerprint`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${sessionState.session_token}`
            },
            body: JSON.stringify({
                fingerprint_code: fingerprintValue
            })
        });
        
        const data = await response.json();
        
        // ZERO-TRUST: Backend determines final status
        // Frontend only displays backend's message
        showResultScreen(data);
        
    } catch (error) {
        showStatus('fingerprintStatus', 'Connection error. Please try again.', 'error');
    } finally {
        hideLoading();
    }
}

// ==========================================
// Step 4: Result Screen
// ==========================================

function showResultScreen(data) {
    // Backend provides all display information
    // Frontend does NOT interpret status
    
    const resultContainer = document.querySelector('.result-container');
    const resultTitle = document.getElementById('resultTitle');
    const resultMessage = document.getElementById('resultMessage');
    const resultDetails = document.getElementById('resultDetails');
    
    // Use backend-provided display message
    resultTitle.textContent = data.title || 'Verification Complete';
    resultMessage.textContent = data.display_msg || data.message || '';
    
    // Set visual style based on backend status
    resultContainer.className = 'result-container';
    if (data.status === 'complete' || data.status === 'success') {
        resultContainer.classList.add('success');
    } else if (data.status === 'reject' || data.status === 'failed') {
        resultContainer.classList.add('error');
    } else {
        resultContainer.classList.add('warning');
    }
    
    // Optional details from backend
    if (data.details) {
        resultDetails.textContent = data.details;
    } else {
        resultDetails.textContent = '';
    }
    
    showScreen('resultScreen');
}

// ==========================================
// Step 5: Reset Terminal
// ==========================================

function resetTerminal() {
    // Stop camera if active
    if (camera) {
        camera.stop();
        camera = null;
    }
    
    // Clear all state
    sessionState = {
        session_token: null,
        current_step: 'welcome'
    };
    
    // Clear all input fields
    document.getElementById('qrInput').value = '';
    document.getElementById('fingerprintInput').value = '';
    
    // Hide all status messages
    hideStatus('qrStatus');
    hideStatus('faceStatus');
    hideStatus('fingerprintStatus');
    
    // Return to welcome screen
    showScreen('welcomeScreen');
}

// ==========================================
// Event Listeners
// ==========================================

document.addEventListener('DOMContentLoaded', () => {
    // Setup anti-tamper measures
    setupAntiTamper();
    
    // Welcome screen - Start button
    document.getElementById('startBtn').addEventListener('click', () => {
        showScreen('qrScreen');
        // Auto-focus QR input
        setTimeout(() => {
            document.getElementById('qrInput').focus();
        }, 300);
    });
    
    // QR screen - Auto-submit on Enter
    document.getElementById('qrInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleQRSubmit();
        }
    });
    
    // QR screen - Cancel button
    document.getElementById('qrCancelBtn').addEventListener('click', resetTerminal);
    
    // Face screen - Capture button
    document.getElementById('captureBtn').addEventListener('click', handleFaceCapture);
    
    // Face screen - Cancel button
    document.getElementById('faceCancelBtn').addEventListener('click', () => {
        if (camera) camera.stop();
        resetTerminal();
    });
    
    // Fingerprint screen - Auto-submit on Enter
    document.getElementById('fingerprintInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleFingerprintSubmit();
        }
    });
    
    // Fingerprint screen - Submit button
    document.getElementById('fingerprintSubmitBtn').addEventListener('click', handleFingerprintSubmit);
    
    // Fingerprint screen - Cancel button
    document.getElementById('fingerprintCancelBtn').addEventListener('click', () => {
        if (camera) camera.stop();
        resetTerminal();
    });
    
    // Result screen - Reset button
    document.getElementById('resetBtn').addEventListener('click', resetTerminal);
    
    // Close loading overlay on click (emergency escape)
    document.getElementById('loadingOverlay').addEventListener('click', hideLoading);
});

// ==========================================
// Session Flow Summary
// ==========================================

/*
ZERO-TRUST FLOW:

1. QR Input → POST /api/kiosk/verify-qr
   Backend returns: { session_token, next_step: "face" }
   Frontend stores session_token, shows face screen

2. Face Capture → POST /api/kiosk/verify-face with Authorization header
   Backend returns: { next_step: "fingerprint" }
   Frontend shows fingerprint screen

3. Fingerprint Input → POST /api/kiosk/verify-fingerprint with Authorization header
   Backend returns: { status: "complete", display_msg: "Attendance Recorded" }
   Frontend displays backend message on result screen

4. Reset → Clears all state and returns to welcome

SECURITY MODEL:
- Frontend makes ZERO verification decisions
- All logic is on backend
- Frontend is stateless and dumb
- session_token ensures same user completes all steps
- Camera captures raw frames only (no face detection)
- Fingerprint is raw string (no validation)
*/
