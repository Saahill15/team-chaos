import os
import cv2
import numpy as np
import pickle
from sklearn.ensemble import RandomForestClassifier

MODEL_PATH = "model.pkl"

# ---- Data Augmentation for better training ----
def augment_face_image(face_gray):
    """Create augmented versions of face image for better training"""
    augmented = [face_gray]
    
    # Brightness variations
    bright = cv2.convertScaleAbs(face_gray, alpha=1.2, beta=10)
    dark = cv2.convertScaleAbs(face_gray, alpha=0.8, beta=-10)
    augmented.extend([bright, dark])
    
    # Slight rotations
    h, w = face_gray.shape
    for angle in [-5, 5]:
        M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1.0)
        rotated = cv2.warpAffine(face_gray, M, (w, h))
        augmented.append(rotated)
    
    # Horizontal flip
    flipped = cv2.flip(face_gray, 1)
    augmented.append(flipped)
    
    return augmented

# ---- Utility: extract face crop -> small grayscale vector (embedding) ----
def crop_face_and_embed(bgr_image, detection):
    h, w = bgr_image.shape[:2]
    bbox = detection.location_data.relative_bounding_box
    x1 = int(max(0, bbox.xmin * w))
    y1 = int(max(0, bbox.ymin * h))
    x2 = int(min(w, (bbox.xmin + bbox.width) * w))
    y2 = int(min(h, (bbox.ymin + bbox.height) * h))
    if x2 <= x1 or y2 <= y1:
        return None
    face = bgr_image[y1:y2, x1:x2]
    # Convert to grayscale and apply histogram equalization for better feature extraction
    face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
    
    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) for better lighting normalization
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    face = clahe.apply(face)
    
    # Apply Gaussian blur to reduce noise
    face = cv2.GaussianBlur(face, (3, 3), 0)
    
    face = cv2.resize(face, (64,64), interpolation=cv2.INTER_AREA)  # Increased to 64x64 for more features
    emb = face.flatten().astype(np.float32) / 255.0
    return emb

def extract_embedding_for_image(stream_or_bytes):
    # accepts a file-like stream (werkzeug FileStorage.stream) or numpy array
    try:
        import mediapipe as mp
        mp_face_detection = mp.solutions.face_detection
        mp_face = mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
    except AttributeError:
        # Fallback if mediapipe doesn't have solutions
        print("Warning: MediaPipe face detection not available, using basic detection")
        return extract_embedding_basic(stream_or_bytes)
    
    # Handle different input types
    if isinstance(stream_or_bytes, np.ndarray):
        img = stream_or_bytes
    else:
        # read image from stream into numpy BGR
        data = stream_or_bytes.read()
        arr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    
    if img is None:
        return None
    results = mp_face.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    if not results.detections:
        return None
    emb = crop_face_and_embed(img, results.detections[0])
    return emb

def extract_embedding_basic(stream_or_bytes):
    """Fallback face detection using OpenCV Haar Cascade with enhanced preprocessing"""
    # Handle different input types
    if isinstance(stream_or_bytes, np.ndarray):
        img = stream_or_bytes
    else:
        data = stream_or_bytes.read()
        arr = np.frombuffer(data, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    
    if img is None:
        return None
    
    # Try multiple scales for better detection
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Try with different parameters for better detection
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(30, 30))
    
    if len(faces) == 0:
        # Try again with more lenient parameters
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(20, 20))
    
    if len(faces) == 0:
        return None
    
    # Use largest face
    fx, fy, fw, fh = max(faces, key=lambda f: f[2] * f[3])
    face = img[fy:fy+fh, fx:fx+fw]
    face = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
    
    # Apply CLAHE for better lighting normalization (same as training)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    face = clahe.apply(face)
    
    # Apply Gaussian blur to reduce noise
    face = cv2.GaussianBlur(face, (3, 3), 0)
    
    # Resize to match training size
    face = cv2.resize(face, (64,64), interpolation=cv2.INTER_AREA)
    emb = face.flatten().astype(np.float32) / 255.0
    return emb

# ---- Load model helpers ----
def load_model_if_exists():
    model_path = os.path.join(os.path.dirname(__file__), MODEL_PATH)
    if not os.path.exists(model_path):
        return None
    with open(model_path, "rb") as f:
        return pickle.load(f)

def predict_with_model(clf, emb):
    # returns label and confidence (max probability)
    proba = clf.predict_proba([emb])[0]
    idx = np.argmax(proba)
    label = clf.classes_[idx]
    conf = float(proba[idx])
    
    # Additional validation: check if top prediction is significantly higher than second
    sorted_proba = np.sort(proba)[::-1]
    if len(sorted_proba) > 1:
        confidence_gap = sorted_proba[0] - sorted_proba[1]
        # If the gap is too small, reduce overall confidence
        if confidence_gap < 0.15:
            conf = conf * 0.85  # Penalize uncertain predictions
    
    return label, conf

# ---- Training function used in background ----
def train_model_background(dataset_dir, progress_callback=None):
    """
    dataset_dir/
        student_id/
            img1.jpg
            img2.jpg
    progress_callback(progress_percent, message) -> optional
    """
    try:
        import mediapipe as mp
        mp_face_detection = mp.solutions.face_detection
        mp_face = mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
        use_mediapipe = True
    except AttributeError:
        print("Warning: MediaPipe not available, using OpenCV Haar Cascade")
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        use_mediapipe = False

    X = []
    y = []
    student_dirs = [d for d in os.listdir(dataset_dir) if os.path.isdir(os.path.join(dataset_dir, d))]
    total_students = max(1, len(student_dirs))
    processed = 0

    for sid in student_dirs:
        folder = os.path.join(dataset_dir, sid)
        files = [f for f in os.listdir(folder) if f.lower().endswith((".jpg",".jpeg",".png"))]
        student_embeddings = []
        
        for fn in files:
            path = os.path.join(folder, fn)
            img = cv2.imread(path)
            if img is None:
                continue
            
            if use_mediapipe:
                results = mp_face.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
                if not results.detections:
                    continue
                emb = crop_face_and_embed(img, results.detections[0])
            else:
                # Use Haar Cascade fallback with same preprocessing as attendance
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(30, 30))
                if len(faces) == 0:
                    # Try with more lenient parameters
                    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(20, 20))
                if len(faces) == 0:
                    continue
                fx, fy, fw, fh = max(faces, key=lambda f: f[2] * f[3])
                face = img[fy:fy+fh, fx:fx+fw]
                face_gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
                
                # Apply CLAHE for better lighting normalization
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
                face_gray = clahe.apply(face_gray)
                
                # Apply Gaussian blur to reduce noise
                face_gray = cv2.GaussianBlur(face_gray, (3, 3), 0)
                
                # Generate augmented versions for better training
                augmented_faces = augment_face_image(face_gray)
                
                for aug_face in augmented_faces:
                    aug_resized = cv2.resize(aug_face, (64,64), interpolation=cv2.INTER_AREA)
                    emb = aug_resized.flatten().astype(np.float32) / 255.0
                    student_embeddings.append(emb)
                
                continue  # Skip the emb check below since we handled it
            
            if emb is None:
                continue
            student_embeddings.append(emb)
        
        # Add all embeddings for this student
        for emb in student_embeddings:
            X.append(emb)
            y.append(sid)  # Keep as string ID
            
        processed += 1
        if progress_callback:
            pct = int((processed/total_students)*80)
            progress_callback(pct, f"Processed {processed}/{total_students} students ({len(student_embeddings)} samples)")

    if len(X) == 0:
        if progress_callback:
            progress_callback(0, "No training data found")
        return

    # convert
    X = np.stack(X)
    y = np.array(y)

    # fit RandomForest with optimized parameters for better generalization
    if progress_callback:
        progress_callback(85, "Training RandomForest...")
    clf = RandomForestClassifier(
        n_estimators=500,          # Increased from 200 for better accuracy
        max_depth=30,              # Increased from 20 for more complex patterns
        min_samples_split=2,       # More sensitive to patterns
        min_samples_leaf=1,        # Finer granularity
        max_features='sqrt',       # Optimize feature selection
        n_jobs=-1,
        class_weight='balanced',   # Handle class imbalance
        random_state=42,
        bootstrap=True,            # Use bootstrap sampling
        oob_score=True            # Enable out-of-bag score for validation
    )
    clf.fit(X, y)

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(clf, f)

    if progress_callback:
        progress_callback(100, "Training complete")

def auto_train_if_needed(dataset_dir="dataset", force=False):
    """Automatically train model if it doesn't exist or if forced"""
    model_path = os.path.join(os.path.dirname(__file__), MODEL_PATH)
    dataset_path = os.path.join(os.path.dirname(__file__), "..", dataset_dir)
    
    # Check if model exists and if we should skip training
    if os.path.exists(model_path) and not force:
        print("✅ Model already exists, skipping training")
        return True
    
    # Check if dataset exists
    if not os.path.exists(dataset_path):
        print(f"⚠️ Dataset not found at {dataset_path}")
        return False
    
    # Check if dataset has students
    student_dirs = [d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))]
    if len(student_dirs) == 0:
        print("⚠️ No student folders found in dataset")
        return False
    
    print(f"\n🎓 Auto-training model with {len(student_dirs)} students...")
    
    def progress_cb(pct, msg):
        print(f"   [{pct}%] {msg}")
    
    try:
        # Change to backend directory for model saving
        old_dir = os.getcwd()
        os.chdir(os.path.dirname(__file__))
        
        train_model_background(dataset_path, progress_callback=progress_cb)
        
        os.chdir(old_dir)
        print("✅ Model training complete!")
        return True
    except Exception as e:
        print(f"❌ Training failed: {e}")
        if 'old_dir' in locals():
            os.chdir(old_dir)
        return False
