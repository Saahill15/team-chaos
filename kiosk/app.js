// ==========================================
// Zero-Trust Kiosk Application
// DUMB CLIENT - No Security Logic
// All verification happens on backend
// ==========================================

// ==========================================
// Configuration
// ==========================================

const API_BASE_URL = 'http://localhost:5001/api/kiosk';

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
let cameraStream = null;  // Single persistent camera stream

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

let qrScanner = null;
let qrScannerActive = false;

async function startQRScanner() {
    const qrVideo = document.getElementById('qrVideo');
    const qrCanvas = document.getElementById('qrCanvas');
    const qrCameraContainer = document.getElementById('qrCameraContainer');
    const qrScanBtn = document.getElementById('qrScanBtn');
    const qrInput = document.getElementById('qrInput');
    
    try {
        showLoading('📷 Starting camera...');
        
        // Open camera ONCE if not already open
        if (!cameraStream) {
            let stream = null;
            
            try {
                // Try back camera first
                stream = await navigator.mediaDevices.getUserMedia({
                    video: { 
                        facingMode: 'environment',
                        width: { ideal: 1280 },
                        height: { ideal: 720 }
                    },
                    audio: false
                });
            } catch (backCameraError) {
                console.warn('Back camera not available, trying any camera:', backCameraError);
                // Fallback to any available camera
                try {
                    stream = await navigator.mediaDevices.getUserMedia({
                        video: { 
                            width: { ideal: 1280 },
                            height: { ideal: 720 }
                        },
                        audio: false
                    });
                } catch (anyCameraError) {
                    throw anyCameraError;
                }
            }
            
            if (!stream) {
                throw new Error('Failed to get camera stream');
            }
            
            cameraStream = stream;  // Keep this stream open for entire session
        }
        
        // Attach to QR video
        qrVideo.srcObject = cameraStream;
        qrScanner = cameraStream;
        qrScannerActive = true;
        
        // Show camera container
        qrCameraContainer.style.display = 'block';
        qrInput.closest('.input-section').style.display = 'none';
        qrScanBtn.textContent = '❌ Stop Scanner';
        qrScanBtn.classList.remove('btn-primary');
        qrScanBtn.classList.add('btn-secondary');
        
        hideLoading();
        showStatus('qrStatus', '✓ Camera ready - Position QR code in frame', 'success');
        
        // Wait for video to load
        await Promise.race([
            new Promise((resolve) => {
                qrVideo.onloadedmetadata = resolve;
            }),
            new Promise((reject) => {
                setTimeout(() => reject(new Error('Camera stream timeout')), 5000);
            })
        ]);
        
        // Play video
        const playPromise = qrVideo.play();
        if (playPromise !== undefined) {
            await playPromise.catch(err => {
                console.warn('Video play warning:', err);
            });
        }
        
        // Start QR scanning
        scanQRCode(qrVideo, qrCanvas);
        
    } catch (error) {
        hideLoading();
        console.error('QR scanner error:', error);
        
        let errorMsg = '❌ Camera access denied.';
        
        if (error.name === 'NotAllowedError') {
            errorMsg = '❌ Camera permission denied. Please allow camera access in your browser settings.';
        } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
            errorMsg = '❌ No camera found. Please connect a camera device.';
        } else if (error.name === 'NotReadableError') {
            errorMsg = '❌ Camera is in use by another application. Please close it and try again.';
        } else if (error.name === 'OverconstrainedError') {
            errorMsg = '❌ Camera does not meet requirements. Try using manual entry instead.';
        } else if (error.message.includes('timeout')) {
            errorMsg = '❌ Camera initialization timeout. Please check your camera connection.';
        } else {
            errorMsg = '❌ ' + (error.message || 'Camera error occurred.');
        }
        
        showStatus('qrStatus', errorMsg + '\n💡 Use manual entry: A101, A102, A103, A104, A105', 'error');
        stopQRScanner();
    }
}

function stopQRScanner() {
    // Just stop the QR scanning loop - DO NOT close the camera stream
    // The camera will be reused for face verification
    qrScannerActive = false;
    
    const qrCameraContainer = document.getElementById('qrCameraContainer');
    const qrScanBtn = document.getElementById('qrScanBtn');
    const qrInput = document.getElementById('qrInput');
    
    qrCameraContainer.style.display = 'none';
    qrInput.closest('.input-container').style.display = 'block';
    qrScanBtn.innerHTML = '<span class="btn-icon">📷</span> Scan QR Code';
    qrScanBtn.classList.remove('btn-error');
    qrScanBtn.classList.add('btn-primary');
}

function scanQRCode(video, canvas) {
    if (!qrScannerActive) return;
    
    const canvasContext = canvas.getContext('2d');
    
    if (video.readyState === video.HAVE_ENOUGH_DATA) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvasContext.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        const imageData = canvasContext.getImageData(0, 0, canvas.width, canvas.height);
        
        // Use jsQR library to detect QR codes
        if (typeof jsQR !== 'undefined') {
            const code = jsQR(imageData.data, imageData.width, imageData.height, {
                inversionAttempts: "dontInvert",
            });
            
            if (code && code.data) {
                // QR code detected!
                const qrData = code.data.trim();
                console.log('QR Code detected:', qrData);
                
                // Stop scanner
                stopQRScanner();
                
                // Fill input and submit
                const qrInput = document.getElementById('qrInput');
                qrInput.value = qrData;
                
                showStatus('qrStatus', '📷 QR code detected, verifying...', 'info');
                
                // Auto-submit after brief delay
                setTimeout(() => {
                    handleQRSubmit();
                }, 500);
                
                return; // Stop scanning
            }
        } else {
            // jsQR not loaded - show manual entry hint
            console.warn('jsQR library not loaded');
            showStatus('qrStatus', '💡 QR scanner unavailable. Please use manual entry (A101, A102, etc.)', 'info');
            stopQRScanner();
            return;
        }
    }
    
    // Continue scanning
    if (qrScannerActive) {
        requestAnimationFrame(() => scanQRCode(video, canvas));
    }
}

async function handleQRSubmit() {
    const qrInput = document.getElementById('qrInput');
    const qrValue = qrInput.value.trim();
    
    // Stop scanner if active
    if (qrScannerActive) {
        stopQRScanner();
    }
    
    // Simple empty check (no validation logic)
    if (!qrValue) {
        showStatus('qrStatus', '⚠️ Please enter your Student ID or scan QR code', 'error');
        qrInput.focus();
        return;
    }
    
    hideStatus('qrStatus');
    showLoading('🔍 Verifying Student ID...');
    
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
            
            // Show student info if provided
            if (data.student_info) {
                showStatus('qrStatus', `✓ Verified! Welcome ${data.student_info.name}! (ID: ${data.student_info.id})`, 'success');
                setTimeout(() => {
                    hideStatus('qrStatus');
                }, 1500);
            } else {
                showStatus('qrStatus', `✓ Student ID verified!`, 'success');
                setTimeout(() => {
                    hideStatus('qrStatus');
                }, 1500);
            }
            
            // Backend tells us which step to show next
            if (data.next_step === 'face') {
                setTimeout(() => {
                    showScreen('faceScreen');
                    initializeFaceCapture();
                }, 1600);
            } else {
                showStatus('qrStatus', 'Unexpected response from server', 'error');
            }
        } else {
            // Backend rejected QR code
            const errorMsg = data.error || data.message || 'Invalid Student ID';
            showStatus('qrStatus', `❌ ${errorMsg}\n💡 Demo IDs: A101, A102, A103, A0987, A7878, A7879`, 'error');
            qrInput.value = '';
            qrInput.focus();
        }
    } catch (error) {
        hideLoading();
        console.error('QR verification error:', error);
        showStatus('qrStatus', '❌ Connection error. Please check if the server is running and try again.', 'error');
        qrInput.focus();
    }
}

// ==========================================
// Step 2: Face Capture
// ==========================================

async function initializeFaceCapture() {
    const videoElement = document.getElementById('faceVideo');
    
    try {
        showLoading('📷 Transitioning to face verification...');
        
        // Use the existing camera stream - it's already open from QR scanning
        if (!cameraStream) {
            throw new Error('No camera stream available. Please scan QR code first.');
        }
        
        // Attach the same persistent stream to the face video element
        videoElement.srcObject = cameraStream;
        
        hideLoading();
        showStatus('faceStatus', '✓ Camera ready - Scanning for your face...', 'success');
        
        // Wait for video to be ready
        if (videoElement.readyState < 2) {
            await new Promise((resolve) => {
                videoElement.onloadedmetadata = resolve;
            });
        }
        
        // Ensure video is playing
        const playPromise = videoElement.play();
        if (playPromise !== undefined) {
            await playPromise.catch(err => {
                console.warn('Video play warning:', err);
            });
        }
        
        // Start continuous face capture
        setTimeout(() => {
            startContinuousFaceCapture();
        }, 500);
        
    } catch (error) {
        hideLoading();
        console.error('Face initialization error:', error);
        showStatus('faceStatus', '❌ ' + (error.message || 'Face camera error.') + '\n💡 Please try again.', 'error');
    }
}

async function startContinuousFaceCapture() {
    const videoElement = document.getElementById('faceVideo');
    
    if (!cameraStream || !videoElement || !videoElement.srcObject) {
        showStatus('faceStatus', '❌ Camera not active. Please try again.', 'error');
        return;
    }

    if (!sessionState.session_token) {
        showStatus('faceStatus', '❌ No active session. Please scan QR code first.', 'error');
        return;
    }

    // Continuously capture frames every 1 second
    const captureInterval = setInterval(async () => {
        // Stop if stream is no longer active
        if (!cameraStream) {
            clearInterval(captureInterval);
            return;
        }

        try {
            // Capture frame from video to canvas
            const canvas = document.getElementById('faceCanvas');
            const ctx = canvas.getContext('2d');
            
            canvas.width = videoElement.videoWidth;
            canvas.height = videoElement.videoHeight;
            ctx.drawImage(videoElement, 0, 0);
            
            // Convert canvas to JPEG blob
            const faceBlob = await new Promise(resolve => {
                canvas.toBlob(resolve, 'image/jpeg', 0.9);
            });
            
            // Convert to base64
            const reader = new FileReader();
            const base64Promise = new Promise((resolve) => {
                reader.onloadend = () => resolve(reader.result);
                reader.readAsDataURL(faceBlob);
            });
            const faceImage = await base64Promise;
            
            // Send to backend for verification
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
            
            // Follow backend instructions
            if (data.success && data.next_step === 'fingerprint') {
                // Face verified - proceed to fingerprint
                clearInterval(captureInterval);
                
                showStatus('faceStatus', '✓ Face verified successfully!', 'success');
                
                // Camera stays open (will be released on reset)
                
                setTimeout(() => {
                    hideStatus('faceStatus');
                    showScreen('fingerprintScreen');
                    focusFingerprintInput();
                }, 1000);
            } else if (data.next_step === 'retry') {
                // Keep trying
                showStatus('faceStatus', '❌ ' + (data.error || 'Face not recognized. Try again...'), 'error');
            } else if (data.error) {
                // Show error but continue
                showStatus('faceStatus', '❌ ' + data.error, 'error');
            }
        } catch (error) {
            // Continue on error
            console.error('Face capture error:', error);
            showStatus('faceStatus', '⏳ Scanning...', 'info');
        }
    }, 1000);  // Capture every 1 second
}

async function handleFaceCapture() {
    if (!sessionState.session_token) {
        showStatus('faceStatus', '❌ No active session. Please scan QR code first.', 'error');
        setTimeout(resetTerminal, 2000);
        return;
    }
    
    if (!camera || !camera.isActive()) {
        showStatus('faceStatus', '❌ Camera not initialized. Restarting...', 'error');
        setTimeout(() => initializeFaceCapture(), 1000);
        return;
    }
    
    hideStatus('faceStatus');
    
    // Show liveness checking indicator
    const livenessIndicator = document.getElementById('livenessIndicator');
    livenessIndicator.className = 'liveness-indicator checking';
    livenessIndicator.querySelector('.liveness-text').textContent = '🔍 Checking Liveness...';
    
    showLoading('📸 Capturing and analyzing face...');
    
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
        
        // Check anti-spoofing results
        if (data.anti_spoofing) {
            const { is_live, confidence } = data.anti_spoofing;
            if (is_live) {
                livenessIndicator.className = 'liveness-indicator';
                livenessIndicator.querySelector('.liveness-text').textContent = `✅ Live (${Math.round(confidence * 100)}%)`;
            } else {
                livenessIndicator.className = 'liveness-indicator failed';
                livenessIndicator.querySelector('.liveness-text').textContent = '❌ Spoof Detected';
            }
        }
        
        // ZERO-TRUST: Follow backend instructions
        if (data.success && data.next_step === 'fingerprint') {
            showStatus('faceStatus', '✓ Face verified successfully!', 'success');
            
            // Stop camera
            if (camera) {
                camera.stop();
                camera = null;
            }
            
            setTimeout(() => {
                hideStatus('faceStatus');
                // Backend approved face - move to fingerprint
                showScreen('fingerprintScreen');
                focusFingerprintInput();
            }, 1500);
        } else if (data.next_step === 'retry') {
            // Backend wants another attempt
            livenessIndicator.className = 'liveness-indicator failed';
            livenessIndicator.querySelector('.liveness-text').textContent = '❌ Verification Failed';
            showStatus('faceStatus', data.message || 'Face not recognized. Try again.', 'error');
        } else {
            // Unexpected response
            livenessIndicator.className = 'liveness-indicator failed';
            showStatus('faceStatus', data.error || data.message || 'Verification failed', 'error');
        }
    } catch (error) {
        hideLoading();
        console.error('Face verification error:', error);
        const livenessIndicator = document.getElementById('livenessIndicator');
        livenessIndicator.className = 'liveness-indicator failed';
        livenessIndicator.querySelector('.liveness-text').textContent = '❌ Error';
        showStatus('faceStatus', '❌ Connection error. Check network and try again.', 'error');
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
    
    if (!sessionState.session_token) {
        showStatus('fingerprintStatus', '❌ Session expired. Please start over.', 'error');
        setTimeout(resetTerminal, 2000);
        return;
    }
    
    // Simple empty check (no validation)
    if (!fingerprintValue) {
        showStatus('fingerprintStatus', '❌ Please enter fingerprint code', 'error');
        fingerprintInput.focus();
        return;
    }
    
    hideStatus('fingerprintStatus');
    showLoading('🔐 Verifying fingerprint and marking attendance...');
    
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
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
            hideLoading();
            showStatus('fingerprintStatus', '❌ ' + (errorData.error || errorData.message || 'Verification failed'), 'error');
            return;
        }
        
        const data = await response.json();
        hideLoading();
        
        // ZERO-TRUST: Backend determines final status
        // Frontend only displays backend's message
        showResultScreen(data);
        
    } catch (error) {
        hideLoading();
        console.error('Fingerprint verification error:', error);
        showStatus('fingerprintStatus', '❌ Connection error. Check network and try again.', 'error');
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
        resultDetails.style.display = 'block';
    } else {
        resultDetails.textContent = '';
        resultDetails.style.display = 'none';
    }
    
    showScreen('resultScreen');
    
    // Auto-reset after 10 seconds
    setTimeout(() => {
        resetTerminal();
    }, 10000);
}

// ==========================================
// Step 5: Reset Terminal
// ==========================================

function resetTerminal() {
    // Stop and release the persistent camera stream
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    
    // Stop camera object if exists
    if (camera) {
        camera.stop();
        camera = null;
    }
    
    // Stop QR scanner if active
    if (qrScannerActive) {
        stopQRScanner();
    }
    
    // Clear all state
    sessionState = {
        session_token: null,
        current_step: 'welcome'
    };
    
    // Clear all input fields
    document.getElementById('qrInput').value = '';
    document.getElementById('fingerprintInput').value = '';
    
    // Reset QR input display
    const qrInput = document.getElementById('qrInput');
    const qrInputContainer = qrInput.closest('.input-container');
    if (qrInputContainer) {
        qrInputContainer.style.display = 'block';
    }
    
    // Hide all status messages
    hideStatus('qrStatus');
    hideStatus('faceStatus');
    hideStatus('fingerprintStatus');
    
    // Return to welcome screen
    showScreen('welcomeScreen');
}
}

// ==========================================
// Initialization & Health Check
// ==========================================

async function checkSystemHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        console.log('✓ System health check passed:', data);
        return true;
    } catch (error) {
        console.error('✗ System health check failed:', error);
        alert('⚠️ Cannot connect to attendance system. Please check if the server is running.');
        return false;
    }
}

// ==========================================
// Event Listeners
// ==========================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('✓ DOM Content Loaded - Initializing kiosk...');
    
    // Check system health on load (non-blocking)
    checkSystemHealth().catch(err => console.error('Health check error:', err));
    
    // Setup anti-tamper measures
    setupAntiTamper();
    
    // Welcome screen - Start button
    const startBtn = document.getElementById('startBtn');
    if (startBtn) {
        console.log('✓ Start button found, adding click listener...');
        startBtn.addEventListener('click', () => {
            console.log('✓ Start button clicked!');
            showScreen('qrScreen');
            // Automatically start camera immediately
            setTimeout(() => {
                startQRScanner();
            }, 100);
        });
    } else {
        console.error('✗ Start button not found!');
    }
    
    // QR screen - Auto-submit on Enter
    document.getElementById('qrInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleQRSubmit();
        }
    });
    
    // QR screen - Scan button
    document.getElementById('qrScanBtn').addEventListener('click', () => {
        if (qrScannerActive) {
            stopQRScanner();
        } else {
            startQRScanner();
        }
    });
    
    // QR screen - Cancel button
    document.getElementById('qrCancelBtn').addEventListener('click', resetTerminal);
    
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
