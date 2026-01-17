// ==========================================
// Attendance Modal Logic
// QR → Face Recognition → Fingerprint Flow
// ==========================================

class AttendanceModal {
    constructor() {
        this.modal = document.getElementById('attendanceModal');
        this.currentStep = 1;
        this.studentId = null;
        this.studentData = null;
        this.faceImage = null;
        this.fingerprintCode = null;
        this.video = null;
        this.canvas = null;
        this.stream = null;
        this.qrScanning = false;
        
        this.initializeElements();
        this.setupEventListeners();
    }
    
    initializeElements() {
        // Buttons
        this.startBtn = document.getElementById('startBtn');
        this.modalClose = document.getElementById('modalClose');
        this.step1Next = document.getElementById('modalStep1Next');
        this.step2Capture = document.getElementById('modalStep2Capture');
        this.step2Back = document.getElementById('modalStep2Back');
        this.step3Submit = document.getElementById('modalStep3Submit');
        this.step3Back = document.getElementById('modalStep3Back');
        this.modalDone = document.getElementById('modalDone');
        
        // Inputs
        this.studentIdInput = document.getElementById('modalStudentId');
        this.fingerprintInput = document.getElementById('modalFingerprintCode');
        
        // Display elements
        this.step2Status = document.getElementById('modalStep2Status');
        this.successMessage = document.getElementById('successMessage');
        this.studentNameDisplay = document.getElementById('studentNameDisplay');
        
        // Video elements
        this.video = document.getElementById('modalFaceVideo');
        this.canvas = document.createElement('canvas');
    }
    
    setupEventListeners() {
        // Open modal
        this.startBtn.addEventListener('click', () => this.open());
        
        // Close modal
        this.modalClose.addEventListener('click', () => this.close());
        this.modal.addEventListener('click', (e) => {
            if (e.target === this.modal) this.close();
        });
        
        // Step 1 - QR Scan (hidden, auto-triggers)
        this.step1Next.addEventListener('click', () => this.processStep1());
        
        // Step 2 - Face Capture
        this.step2Capture.addEventListener('click', () => this.captureFace());
        this.step2Back.addEventListener('click', () => this.goToStep(1));
        
        // Step 3 - Fingerprint
        this.fingerprintInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.step3Submit.click();
        });
        this.step3Submit.addEventListener('click', () => this.processStep3());
        this.step3Back.addEventListener('click', () => this.goToStep(2));
        
        // Done
        this.modalDone.addEventListener('click', () => this.close());
    }
    
    open() {
        console.log('📱 Opening attendance modal...');
        this.modal.classList.add('active');
        this.resetModal();
        // Skip step 1 (student ID) and go directly to step 2 (QR scan with camera)
        this.goToStep(2);
    }
    
    close() {
        console.log('📱 Closing attendance modal...');
        this.modal.classList.remove('active');
        this.stopCamera();
        this.resetModal();
    }
    
    goToStep(stepNum) {
        console.log(`📍 Moving to step ${stepNum}`);
        
        // Hide all steps
        document.querySelectorAll('.modal-step').forEach(step => {
            step.classList.remove('active');
        });
        
        // Show current step
        const stepElement = document.getElementById(`modalStep${stepNum}`);
        if (stepElement) {
            stepElement.classList.add('active');
        }
        
        this.currentStep = stepNum;
        
        // Handle step-specific setup
        if (stepNum === 2) {
            // Step 2: QR Scan (camera for QR code reading)
            setTimeout(() => this.startQRCamera(), 200);
        } else if (stepNum === 3) {
            // Step 3: Fingerprint (close camera, ask for code)
            this.stopCamera();
            this.fingerprintInput.focus();
        } else if (stepNum === 1) {
            this.studentIdInput.focus();
        }
    }
    
    startQRCamera() {
        console.log('📷 Starting camera for QR scanning...');
        this.step2Status.textContent = 'Point camera at QR code...';
        this.step2Capture.textContent = '📸 Scanning QR Code';
        this.step2Capture.disabled = true;
        
        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
            navigator.mediaDevices.getUserMedia({ 
                video: { 
                    facingMode: 'user',
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                } 
            })
            .then((stream) => {
                this.stream = stream;
                this.video.srcObject = stream;
                this.video.play();
                this.qrScanning = true;
                this.step2Status.textContent = '✓ Camera ready - scanning QR code...';
                
                // Start QR detection loop
                this.startQRDetection();
            })
            .catch((error) => {
                console.error('Camera error:', error);
                this.step2Status.textContent = '❌ Cannot access camera';
            });
        }
    }
    
    startQRDetection() {
        if (!this.qrScanning) return;
        
        try {
            // Draw video to canvas
            this.canvas.width = this.video.videoWidth;
            this.canvas.height = this.video.videoHeight;
            const ctx = this.canvas.getContext('2d');
            ctx.drawImage(this.video, 0, 0);
            
            // Try to detect QR code
            const imageData = ctx.getImageData(0, 0, this.canvas.width, this.canvas.height);
            const code = jsQR(imageData.data, imageData.width, imageData.height);
            
            if (code) {
                console.log('✓ QR Code detected:', code.data);
                this.studentId = code.data.toUpperCase();
                this.qrScanning = false;
                this.processQRCode();
                return;
            }
        } catch (error) {
            // Continue scanning
        }
        
        // Continue scanning
        requestAnimationFrame(() => this.startQRDetection());
    }
    
    processQRCode() {
        console.log(`🔍 Processing QR Code: ${this.studentId}`);
        this.step2Status.textContent = 'Validating student...';
        this.step2Capture.disabled = true;
        
        // Simulate student validation (replace with actual API call)
        setTimeout(() => {
            this.studentData = {
                name: `Student ${this.studentId}`,
                student_id: this.studentId
            };
            console.log('✓ Student validated:', this.studentData);
            
            // Transition to facial recognition
            this.transitionToFacialRecognition();
        }, 1000);
    }
    
    transitionToFacialRecognition() {
        console.log('🔄 QR verified - ready for facial recognition');
        
        this.step2Status.textContent = '✓ QR verified! Now position your face and click Capture';
        this.step2Capture.textContent = '📸 Capture Face';
        this.step2Capture.disabled = false;
        
        console.log('Camera stays open for facial recognition');
    }
    
    stopCamera() {
        this.qrScanning = false;
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }
        if (this.video) {
            this.video.srcObject = null;
        }
    }
    
    captureFace() {
        console.log('📸 Capturing face...');
        
        if (!this.video || !this.stream) {
            alert('Camera not ready');
            return;
        }
        
        try {
            // Draw video frame to canvas
            this.canvas.width = this.video.videoWidth;
            this.canvas.height = this.video.videoHeight;
            const ctx = this.canvas.getContext('2d');
            ctx.drawImage(this.video, 0, 0);
            
            // Get image data
            this.faceImage = this.canvas.toDataURL('image/jpeg');
            
            console.log('📸 Face captured, verifying...');
            this.step2Status.textContent = 'Verifying face match...';
            this.step2Capture.disabled = true;
            this.step2Capture.textContent = 'Verifying...';
            
            // Call backend to verify face matches student
            this.verifyFace();
        } catch (error) {
            console.error('Capture error:', error);
            this.step2Status.textContent = '❌ Capture failed';
        }
    }
    
    async verifyFace() {
        try {
            this.step2Status.textContent = 'Verifying face with backend...';
            
            // Send face image to backend for verification
            const response = await fetch('/api/verify-face', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    student_id: this.studentId,
                    face_image: this.faceImage.split(',')[1]  // Send base64 image without prefix
                })
            });
            
            const result = await response.json();
            
            if (result.success && result.verified) {
                // Face verified by backend
                console.log('✅ Face verified by backend!');
                this.step2Status.textContent = `✅ Face verified! Confidence: ${result.confidence || 'HIGH'}`;
                this.step2Capture.textContent = 'Face Verified ✓';
                this.step2Capture.disabled = true;
                
                // Auto advance to step 3 after 1.5 seconds
                setTimeout(() => this.goToStep(3), 1500);
            } else {
                // Face not verified by backend
                console.log('❌ Face verification failed by backend');
                this.step2Status.textContent = '❌ Face does not match student! Try again.';
                this.step2Capture.disabled = false;
                this.step2Capture.textContent = '📸 Retake';
                alert('Face verification failed! The face does not match the registered student.');
            }
        } catch (error) {
            console.error('Face verification error:', error);
            this.step2Status.textContent = '❌ Backend verification failed';
            this.step2Capture.disabled = false;
            this.step2Capture.textContent = '📸 Retake';
            alert('Face verification failed! Error connecting to backend.');
        }
    }
    
    async processStep3() {
        const code = this.fingerprintInput.value.trim();
        
        if (!code) {
            alert('Please enter fingerprint code');
            return;
        }
        
        console.log('🔐 Verifying attendance...');
        this.step3Submit.disabled = true;
        this.step3Submit.textContent = 'Processing...';
        
        try {
            // Call backend API to record attendance
            const response = await fetch('/api/attendance', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    student_id: this.studentId,
                    fingerprint_code: code,
                    face_image: this.faceImage ? this.faceImage.split(',')[1] : null
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                console.log('✓ Attendance recorded');
                this.showSuccess(result.message || 'Attendance Recorded!');
            } else {
                alert(result.message || 'Error recording attendance');
                this.step3Submit.disabled = false;
                this.step3Submit.textContent = 'Verify';
            }
        } catch (error) {
            console.error('Attendance error:', error);
            alert('Error recording attendance. Please try again.');
            this.step3Submit.disabled = false;
            this.step3Submit.textContent = 'Verify';
        }
    }
    
    showSuccess(message) {
        this.successMessage.textContent = message;
        
        if (this.studentData) {
            this.studentNameDisplay.textContent = 
                `Student: ${this.studentData.name || this.studentData.student_name || this.studentId}`;
        }
        
        // Show success screen
        document.querySelectorAll('.modal-step').forEach(step => {
            step.classList.remove('active');
        });
        document.getElementById('modalSuccess').classList.add('active');
        this.stopCamera();
        console.log('✅ Attendance marked successfully!');
    }
    
    resetModal() {
        this.currentStep = 1;
        this.studentId = null;
        this.studentData = null;
        this.faceImage = null;
        this.fingerprintCode = null;
        this.qrScanning = false;
        
        this.studentIdInput.value = '';
        this.fingerprintInput.value = '';
        this.step2Capture.textContent = 'Capture Face';
        this.step2Capture.disabled = false;
        this.step3Submit.disabled = false;
        this.step3Submit.textContent = 'Verify';
        
        this.stopCamera();
    }
}

// Initialize modal when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.attendanceModal = new AttendanceModal();
    console.log('✓ Attendance modal initialized');
});
