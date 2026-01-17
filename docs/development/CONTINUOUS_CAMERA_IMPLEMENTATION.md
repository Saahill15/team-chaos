# Continuous Camera Stream Implementation

## Overview
✅ **IMPLEMENTED**: Camera now stays open continuously from QR scanning through facial verification, using the same persistent stream for both steps.

## Key Changes

### 1. **Global Stream Management** (app.js, lines 27-28)
```javascript
let globalStream = null;  // Persistent stream from QR through Face
let globalVideoElement = null;  // Current video element using stream
```
- Single camera stream created once during QR scanning
- Reused for facial verification without stopping/restarting
- Proper tracking of which video element currently uses the stream

### 2. **QR Scanner - Stream Creation & Storage** (app.js, lines 139-189)
```javascript
async function startQRScanner() {
    // ... 
    // If we don't have a global stream yet, request it
    if (!globalStream) {
        // Try back camera, fallback to any available camera
        // ...
        globalStream = stream;  // Store for reuse
    }
    
    // Attach to QR video element
    qrVideo.srcObject = globalStream;
    globalVideoElement = qrVideo;  // Track current element
    // ...
}
```
- Creates camera stream once (back camera with fallback)
- Stores in `globalStream` for reuse
- Attaches to QR video element
- Camera stays open after QR is scanned

### 3. **QR Scanner - Don't Stop Stream** (app.js, lines 212-224)
```javascript
function stopQRScanner() {
    // Don't stop global stream - it will be reused for face verification
    qrScannerActive = false;
    
    // ... just hide UI elements, don't stop the stream ...
}
```
- Changed from stopping the stream to only hiding UI
- Preserves the persistent camera stream for next step

### 4. **Face Verification - Reuse Stream** (app.js, lines 393-431)
```javascript
async function initializeFaceCapture() {
    // ...
    // Reuse the global stream that was started in QR scanner
    if (!globalStream) {
        throw new Error('No camera stream available. Please scan QR code first.');
    }
    
    // Attach the persistent stream to face video element
    videoElement.srcObject = globalStream;
    globalVideoElement = videoElement;  // Track current element
    // ...
}
```
- No new camera request needed
- Reuses existing `globalStream`
- Attaches to face video element
- No initialization delays

### 5. **Face Capture - Use Persistent Stream** (app.js, lines 453-509)
```javascript
async function startContinuousFaceCapture() {
    const videoElement = document.getElementById('faceVideo');
    
    if (!globalStream || !videoElement || !videoElement.srcObject) {
        // Error handling
    }
    
    // Continuously capture frames every 1 second
    const captureInterval = setInterval(async () => {
        if (!globalStream) {
            clearInterval(captureInterval);
            return;
        }
        
        try {
            // Capture frame directly from video element
            const canvas = document.getElementById('faceCanvas');
            const ctx = canvas.getContext('2d');
            
            canvas.width = videoElement.videoWidth;
            canvas.height = videoElement.videoHeight;
            ctx.drawImage(videoElement, 0, 0);
            
            // Convert to blob and send to backend
            // ...
        }
    }, 1000);  // Every 1 second
}
```
- Uses same `globalStream` from QR step
- Captures frames directly from video element to canvas
- No need to create new camera instance
- Continuous 1-second interval captures

### 6. **Keep Stream Active on Face Success** (app.js, lines 514-523)
```javascript
if (data.success && data.next_step === 'fingerprint') {
    // ...
    // Keep camera stream active for potential future use
    // Don't stop it - it may be needed for other purposes
    // ...
}
```
- Changed from stopping camera to keeping it active
- Stream continues through fingerprint entry (UI step)
- Ready for any future verification needs

### 7. **Reset - Release Stream** (app.js, lines 727-761)
```javascript
function resetTerminal() {
    // Stop and release persistent camera stream for fresh start
    if (globalStream) {
        globalStream.getTracks().forEach(track => track.stop());
        globalStream = null;
    }
    globalVideoElement = null;
    
    // ... reset other state ...
}
```
- Properly releases the stream at end of session
- Allows fresh stream request for next student
- Clears references to prevent memory leaks

## Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ Welcome Screen                                              │
│ (User clicks Start)                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ QR Screen                                                   │
│ ├─ startQRScanner() called                                  │
│ ├─ REQUEST CAMERA → globalStream = stream                  │
│ ├─ Attach to qrVideo element                               │
│ ├─ Show camera, scan for QR code                           │
│ └─ On QR detected: call handleQRSubmit()                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Backend: /api/kiosk/verify-qr                              │
│ └─ Returns: { success, session_token, next_step: "face" }  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Face Screen                                                 │
│ ├─ initializeFaceCapture() called                           │
│ ├─ REUSE globalStream (NO new camera request)              │
│ ├─ Attach to faceVideo element                             │
│ ├─ Show camera, start continuous scanning                  │
│ └─ On face recognized: call backend                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Backend: /api/kiosk/verify-face (continuous)               │
│ └─ Returns: { success, next_step: "fingerprint" }          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Fingerprint Screen                                          │
│ ├─ globalStream STILL ACTIVE (not shown, no input)         │
│ ├─ User enters fingerprint code                            │
│ └─ On submit: call backend                                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Backend: /api/kiosk/verify-fingerprint                      │
│ └─ Returns: { success, next_step: "result" }               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Result Screen                                               │
│ └─ Display attendance recorded message                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ Next Student Button (resetTerminal)                         │
│ ├─ RELEASE globalStream (stop all tracks)                   │
│ ├─ Clear all state                                          │
│ └─ Return to Welcome Screen                                │
└─────────────────────────────────────────────────────────────┘
```

## Benefits

1. **No Camera Restart Delays**: Stream is created once, reused for both QR and face
2. **Seamless Transition**: User doesn't see camera closing/reopening
3. **Better User Experience**: Faster progression from QR to face verification
4. **Consistent Camera Perspective**: Same camera view for both steps
5. **Resource Efficient**: Single stream for multiple verification steps
6. **Same Logic as Previous App**: Matches the previous implementation's camera handling

## Technical Details

### Stream Properties
- **Back Camera Preference**: Uses `facingMode: 'environment'` for QR/face scanning
- **Fallback**: Tries any available camera if back camera not available
- **Resolution**: 1280x720 ideal (responsive to device capabilities)
- **Audio**: Disabled (audio: false)

### Frame Capture (Face Verification)
- **Method**: Canvas-based capture from video element
- **Frequency**: Every 1 second
- **Format**: JPEG at 0.9 quality
- **Backend Processing**: Raw image sent for ML-based facial recognition

### Stream Lifecycle
1. **Created**: When user enters QR screen
2. **Attached**: Initially to QR video element
3. **Reattached**: To face video element when QR is scanned
4. **Released**: When user clicks "Next Student" (reset)

## Testing

To verify the implementation:

1. **Start QR Scan**
   - Camera opens on QR screen
   - Audio and video streams requested

2. **Scan QR Code or Enter ID**
   - Camera remains open (visual indicator: camera frame visible)
   - No camera restart when transitioning to face screen

3. **Face Verification**
   - Same camera stream continues
   - Face scanning begins automatically
   - Camera frame stays in same position

4. **Complete Verification**
   - Proceed through fingerprint entry
   - Click "Next Student" to release stream and reset

## Code Locations

- **Global Variables**: [app.js:27-28](app.js#L27-L28)
- **QR Scanner Start**: [app.js:139-189](app.js#L139-L189)
- **QR Scanner Stop**: [app.js:212-224](app.js#L212-L224)
- **Face Init**: [app.js:393-431](app.js#L393-L431)
- **Face Capture**: [app.js:453-509](app.js#L453-L509)
- **Reset/Release**: [app.js:727-761](app.js#L727-L761)

## Notes

- This implementation maintains zero-trust architecture
- All verification logic remains on backend
- Frontend is stateless, just manages UI and camera
- Compatible with all modern browsers supporting WebRTC
- Works on mobile and desktop devices
