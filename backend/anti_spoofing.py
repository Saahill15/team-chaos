"""
Face Anti-Spoofing Module
Prevents photo/video attacks using multiple detection techniques
"""

import cv2
import numpy as np
from datetime import datetime

class AntiSpoofingDetector:
    """
    Multi-layered anti-spoofing detection:
    1. Texture Analysis (LBP - Local Binary Patterns)
    2. Frequency Domain Analysis
    3. Color Space Analysis
    4. Motion Detection
    5. Depth/Quality checks
    """
    
    def __init__(self):
        self.motion_threshold = 5  # Minimum motion required
        self.texture_threshold = 0.015  # LBP variance threshold
        self.frequency_threshold = 50  # Frequency analysis threshold
        
    def detect_liveness(self, image, previous_frame=None):
        """
        Comprehensive liveness detection
        Returns: (is_live, confidence, details)
        """
        if image is None:
            return False, 0.0, {"error": "No image provided"}
        
        scores = {}
        
        # 1. Texture Analysis (LBP)
        texture_score = self._analyze_texture(image)
        scores['texture'] = texture_score
        
        # 2. Frequency Domain Analysis
        frequency_score = self._analyze_frequency(image)
        scores['frequency'] = frequency_score
        
        # 3. Color Space Analysis
        color_score = self._analyze_color_space(image)
        scores['color'] = color_score
        
        # 4. Motion Detection (if previous frame available)
        if previous_frame is not None:
            motion_score = self._detect_motion(image, previous_frame)
            scores['motion'] = motion_score
        else:
            scores['motion'] = 0.5  # Neutral score if no previous frame
        
        # 5. Image Quality & Blur Detection
        quality_score = self._analyze_quality(image)
        scores['quality'] = quality_score
        
        # Calculate weighted confidence
        weights = {
            'texture': 0.25,
            'frequency': 0.20,
            'color': 0.20,
            'motion': 0.20,
            'quality': 0.15
        }
        
        confidence = sum(scores[k] * weights[k] for k in weights.keys())
        
        # Determine if live (threshold: 0.6)
        is_live = confidence > 0.6
        
        details = {
            'scores': scores,
            'confidence': confidence,
            'threshold': 0.6,
            'timestamp': datetime.now().isoformat()
        }
        
        return is_live, confidence, details
    
    def _analyze_texture(self, image):
        """
        LBP (Local Binary Patterns) texture analysis
        Real faces have richer micro-textures than photos/screens
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            
            # Compute LBP
            lbp = self._compute_lbp(gray)
            
            # Calculate variance (real faces have higher variance)
            variance = np.var(lbp)
            
            # Normalize to 0-1 score
            score = min(1.0, variance / 1000.0)
            
            return score
        except Exception as e:
            print(f"Texture analysis error: {e}")
            return 0.5
    
    def _compute_lbp(self, gray_image):
        """Compute Local Binary Pattern"""
        rows, cols = gray_image.shape
        lbp = np.zeros_like(gray_image)
        
        for i in range(1, rows-1):
            for j in range(1, cols-1):
                center = gray_image[i, j]
                code = 0
                code |= (gray_image[i-1, j-1] > center) << 7
                code |= (gray_image[i-1, j] > center) << 6
                code |= (gray_image[i-1, j+1] > center) << 5
                code |= (gray_image[i, j+1] > center) << 4
                code |= (gray_image[i+1, j+1] > center) << 3
                code |= (gray_image[i+1, j] > center) << 2
                code |= (gray_image[i+1, j-1] > center) << 1
                code |= (gray_image[i, j-1] > center) << 0
                lbp[i, j] = code
        
        return lbp
    
    def _analyze_frequency(self, image):
        """
        Frequency domain analysis using FFT
        Real faces have different frequency characteristics than screens/photos
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            
            # Apply FFT
            f = np.fft.fft2(gray)
            fshift = np.fft.fftshift(f)
            magnitude = 20 * np.log(np.abs(fshift) + 1)
            
            # Analyze high-frequency content
            rows, cols = magnitude.shape
            crow, ccol = rows // 2, cols // 2
            
            # Create mask for high frequencies (outer regions)
            mask = np.ones((rows, cols), np.uint8)
            r = 30
            cv2.circle(mask, (ccol, crow), r, 0, -1)
            
            high_freq = magnitude * mask
            high_freq_energy = np.sum(high_freq) / (rows * cols)
            
            # Normalize to 0-1 (real faces have more high-frequency content)
            score = min(1.0, high_freq_energy / 100.0)
            
            return score
        except Exception as e:
            print(f"Frequency analysis error: {e}")
            return 0.5
    
    def _analyze_color_space(self, image):
        """
        Color space analysis (HSV, YCrCb)
        Screens and photos have different color distributions
        """
        try:
            if len(image.shape) != 3:
                return 0.5
            
            # Convert to HSV
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # Analyze saturation channel (real skin has specific saturation range)
            saturation = hsv[:, :, 1]
            sat_mean = np.mean(saturation)
            sat_std = np.std(saturation)
            
            # Real faces typically have saturation in 20-150 range with good variance
            sat_score = 1.0 if 20 < sat_mean < 150 and sat_std > 15 else 0.3
            
            # Convert to YCrCb for skin color detection
            ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
            
            # Skin color range in YCrCb
            skin_mask = cv2.inRange(ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
            skin_ratio = np.sum(skin_mask > 0) / (image.shape[0] * image.shape[1])
            
            # Real faces should have significant skin-colored regions
            skin_score = min(1.0, skin_ratio * 3)
            
            # Combine scores
            score = (sat_score * 0.4 + skin_score * 0.6)
            
            return score
        except Exception as e:
            print(f"Color space analysis error: {e}")
            return 0.5
    
    def _detect_motion(self, current_frame, previous_frame):
        """
        Motion detection between frames
        Real faces show natural micro-movements, photos/videos don't
        """
        try:
            # Convert to grayscale
            gray1 = cv2.cvtColor(previous_frame, cv2.COLOR_BGR2GRAY) if len(previous_frame.shape) == 3 else previous_frame
            gray2 = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY) if len(current_frame.shape) == 3 else current_frame
            
            # Resize to same size if needed
            if gray1.shape != gray2.shape:
                gray2 = cv2.resize(gray2, (gray1.shape[1], gray1.shape[0]))
            
            # Calculate frame difference
            diff = cv2.absdiff(gray1, gray2)
            
            # Calculate motion intensity
            motion = np.mean(diff)
            
            # Normalize (real faces have subtle motion: 5-50 range is good)
            if motion < 2:
                score = 0.2  # Too static (likely photo)
            elif motion > 100:
                score = 0.3  # Too much motion (likely video replay with camera shake)
            else:
                score = min(1.0, motion / 50.0)
            
            return score
        except Exception as e:
            print(f"Motion detection error: {e}")
            return 0.5
    
    def _analyze_quality(self, image):
        """
        Analyze image quality and blur
        Photos/screens often show blur or moiré patterns
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            
            # Calculate Laplacian variance (measure of blur)
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            variance = laplacian.var()
            
            # Normalize (sharp images have variance > 100)
            blur_score = min(1.0, variance / 200.0)
            
            # Check for moiré patterns (common in photos of screens)
            # Using edge detection
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (gray.shape[0] * gray.shape[1])
            
            # Real faces have moderate edge density (0.1-0.3)
            if 0.1 < edge_density < 0.3:
                edge_score = 1.0
            else:
                edge_score = 0.5
            
            # Combine scores
            score = (blur_score * 0.6 + edge_score * 0.4)
            
            return score
        except Exception as e:
            print(f"Quality analysis error: {e}")
            return 0.5
    
    def generate_report(self, is_live, confidence, details):
        """Generate human-readable report"""
        status = "✅ LIVE" if is_live else "❌ SPOOF DETECTED"
        
        report = f"""
=== Anti-Spoofing Report ===
Status: {status}
Overall Confidence: {confidence:.2%}
Threshold: {details['threshold']:.2%}

Detailed Scores:
- Texture Analysis: {details['scores']['texture']:.2%}
- Frequency Analysis: {details['scores']['frequency']:.2%}
- Color Space: {details['scores']['color']:.2%}
- Motion Detection: {details['scores']['motion']:.2%}
- Image Quality: {details['scores']['quality']:.2%}

Timestamp: {details['timestamp']}
"""
        return report
