// ==========================================
// Camera Module - Face Capture
// Zero-Trust Architecture: No face detection
// Only captures raw frames as Blob
// ==========================================

class CameraCapture {
    constructor() {
        this.stream = null;
        this.video = null;
        this.canvas = null;
        this.context = null;
    }

    /**
     * Initialize camera stream
     * @param {HTMLVideoElement} videoElement - Video element to stream to
     * @returns {Promise<void>}
     */
    async initialize(videoElement) {
        this.video = videoElement;
        this.canvas = document.getElementById('faceCanvas');
        this.context = this.canvas.getContext('2d');

        try {
            // Request camera access with video only (no audio)
            // Try with user camera first (front facing)
            let stream = null;
            
            try {
                stream = await navigator.mediaDevices.getUserMedia({
                    video: {
                        width: { ideal: 1280 },
                        height: { ideal: 720 },
                        facingMode: 'user' // Front camera
                    },
                    audio: false
                });
            } catch (frontCameraError) {
                console.warn('Front camera not available, trying any camera:', frontCameraError);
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

            // Attach stream to video element
            this.stream = stream;
            this.video.srcObject = this.stream;
            
            // Wait for video metadata to load with timeout
            return Promise.race([
                new Promise((resolve, reject) => {
                    this.video.onloadedmetadata = () => {
                        const playPromise = this.video.play();
                        if (playPromise !== undefined) {
                            playPromise.then(resolve).catch(reject);
                        } else {
                            resolve();
                        }
                    };
                    this.video.onerror = reject;
                }),
                new Promise((reject) => {
                    setTimeout(() => reject(new Error('Camera stream timeout')), 5000);
                })
            ]);
        } catch (error) {
            console.error('Camera error:', error);
            let errorMsg = 'Camera access denied.';
            
            if (error.name === 'NotAllowedError') {
                errorMsg = 'Camera permission denied. Please allow camera access in browser settings.';
            } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
                errorMsg = 'No camera found. Please connect a camera device.';
            } else if (error.name === 'NotReadableError') {
                errorMsg = 'Camera is in use by another application. Please close it.';
            } else if (error.name === 'OverconstrainedError') {
                errorMsg = 'Camera does not meet requirements.';
            } else if (error.message.includes('timeout')) {
                errorMsg = 'Camera initialization timeout. Check connection.';
            }
            
            throw new Error(errorMsg);
        }
    }

    /**
     * Capture a single frame from video stream
     * Returns raw image data as Blob (no face detection)
     * @returns {Promise<Blob>}
     */
    async captureFrame() {
        if (!this.video || !this.stream) {
            throw new Error('Camera not initialized');
        }

        // Set canvas dimensions to match video
        this.canvas.width = this.video.videoWidth;
        this.canvas.height = this.video.videoHeight;

        // Draw current video frame to canvas
        this.context.drawImage(
            this.video,
            0, 0,
            this.canvas.width,
            this.canvas.height
        );

        // Convert canvas to Blob
        // No face detection or processing - just raw frame data
        return new Promise((resolve, reject) => {
            this.canvas.toBlob(
                (blob) => {
                    if (blob) {
                        resolve(blob);
                    } else {
                        reject(new Error('Failed to capture frame'));
                    }
                },
                'image/jpeg',
                0.95 // Quality (0.0 - 1.0)
            );
        });
    }

    /**
     * Stop camera stream and release resources
     */
    stop() {
        if (this.stream) {
            // Stop all tracks (video)
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }

        if (this.video) {
            this.video.srcObject = null;
        }

        // Clear canvas
        if (this.context && this.canvas) {
            this.context.clearRect(0, 0, this.canvas.width, this.canvas.height);
        }
    }

    /**
     * Check if camera is currently active
     * @returns {boolean}
     */
    isActive() {
        return this.stream !== null && this.stream.active;
    }
}

// Export for use in main app
// Note: Camera module does NOT perform any verification
// It only captures raw frames and sends to backend
window.CameraCapture = CameraCapture;
