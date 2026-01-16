import os
import io
import threading
import sqlite3
import datetime
import json
from flask import Flask, render_template, request, jsonify, send_file, abort
from model import train_model_background, extract_embedding_for_image, MODEL_PATH

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "attendance.db")
DATASET_DIR = os.path.join(APP_DIR, "dataset")
os.makedirs(DATASET_DIR, exist_ok=True)

TRAIN_STATUS_FILE = os.path.join(APP_DIR, "train_status.json")

app = Flask(__name__, static_folder="static", template_folder="templates")

# ---------- DB helpers ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    roll TEXT,
                    class TEXT,
                    section TEXT,
                    reg_no TEXT,
                    created_at TEXT
                )""")
    c.execute("""CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    name TEXT,
                    timestamp TEXT
                )""")
    conn.commit()
    conn.close()

init_db()

# ---------- Anomaly Detection & Security helpers ----------
FAILED_ATTEMPTS_FILE = os.path.join(APP_DIR, "failed_attempts.json")

def log_failed_attempt(student_id, reason, confidence=0.0):
    """Track failed recognition attempts for anomaly detection"""
    attempts = {}
    if os.path.exists(FAILED_ATTEMPTS_FILE):
        with open(FAILED_ATTEMPTS_FILE, "r") as f:
            attempts = json.load(f)
    
    timestamp = datetime.datetime.utcnow().isoformat()
    key = str(student_id) if student_id else "unknown"
    
    if key not in attempts:
        attempts[key] = []
    
    attempts[key].append({
        "timestamp": timestamp,
        "reason": reason,
        "confidence": confidence
    })
    
    # Keep only last 100 attempts per key
    attempts[key] = attempts[key][-100:]
    
    with open(FAILED_ATTEMPTS_FILE, "w") as f:
        json.dump(attempts, f)

def log_successful_attempt(student_id, confidence):
    """Log successful recognition for analytics"""
    attempts = {}
    if os.path.exists(FAILED_ATTEMPTS_FILE):
        with open(FAILED_ATTEMPTS_FILE, "r") as f:
            attempts = json.load(f)
    
    key = f"success_{student_id}"
    if key not in attempts:
        attempts[key] = []
    
    attempts[key].append({
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "confidence": confidence
    })
    
    attempts[key] = attempts[key][-50:]
    
    with open(FAILED_ATTEMPTS_FILE, "w") as f:
        json.dump(attempts, f)

def is_suspicious_activity(student_id):
    """Detect suspicious patterns - too many attempts in short time"""
    if not os.path.exists(FAILED_ATTEMPTS_FILE):
        return False
    
    with open(FAILED_ATTEMPTS_FILE, "r") as f:
        attempts = json.load(f)
    
    key = str(student_id)
    if key not in attempts:
        return False
    
    # Check last 5 minutes
    five_min_ago = datetime.datetime.utcnow() - datetime.timedelta(minutes=5)
    recent_attempts = [
        a for a in attempts[key]
        if datetime.datetime.fromisoformat(a["timestamp"]) > five_min_ago
    ]
    
    # More than 10 attempts in 5 minutes is suspicious
    return len(recent_attempts) > 10

# ---------- Train status helpers ----------
def write_train_status(status_dict):
    with open(TRAIN_STATUS_FILE, "w") as f:
        json.dump(status_dict, f)

def read_train_status():
    if not os.path.exists(TRAIN_STATUS_FILE):
        return {"running": False, "progress": 0, "message": "Not trained"}
    with open(TRAIN_STATUS_FILE, "r") as f:
        return json.load(f)

# ensure initial train status file exists
write_train_status({"running": False, "progress": 0, "message": "No training yet."})

# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")

# Dashboard simple API for attendance stats (last 30 days)
@app.route("/attendance_stats")
def attendance_stats():
    import pandas as pd
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT timestamp FROM attendance", conn)
    conn.close()
    if df.empty:
        from datetime import date, timedelta
        days = [(date.today() - datetime.timedelta(days=i)).strftime("%d-%b") for i in range(29, -1, -1)]
        return jsonify({"dates": days, "counts": [0]*30})
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    last_30 = [ (datetime.date.today() - datetime.timedelta(days=i)) for i in range(29, -1, -1) ]
    counts = [ int(df[df['date'] == d].shape[0]) for d in last_30 ]
    dates = [ d.strftime("%d-%b") for d in last_30 ]
    return jsonify({"dates": dates, "counts": counts})

# -------- Analytics & Anomaly Detection Dashboard --------
@app.route("/analytics", methods=["GET"])
def analytics():
    """Comprehensive analytics including anomalies, failed attempts, and trends"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Total students
    c.execute("SELECT COUNT(*) FROM students")
    total_students = c.fetchone()[0]
    
    # Today's attendance
    today = datetime.date.today().isoformat()
    c.execute("SELECT COUNT(*) FROM attendance WHERE date(timestamp) = ?", (today,))
    today_attendance = c.fetchone()[0]
    
    # This week's attendance
    week_ago = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    c.execute("SELECT COUNT(*) FROM attendance WHERE date(timestamp) >= ?", (week_ago,))
    week_attendance = c.fetchone()[0]
    
    # Average daily attendance (last 7 days)
    avg_daily = week_attendance / 7.0 if week_attendance > 0 else 0
    
    # Most frequent attendees (top 5)
    c.execute("""SELECT name, COUNT(*) as count FROM attendance 
                 WHERE date(timestamp) >= ? 
                 GROUP BY student_id ORDER BY count DESC LIMIT 5""", (week_ago,))
    top_attendees = [{"name": row[0], "count": row[1]} for row in c.fetchall()]
    
    conn.close()
    
    # Failed attempts analysis
    failed_stats = get_failed_attempts_stats()
    
    return jsonify({
        "total_students": total_students,
        "today_attendance": today_attendance,
        "week_attendance": week_attendance,
        "avg_daily_attendance": round(avg_daily, 2),
        "top_attendees": top_attendees,
        "failed_attempts": failed_stats,
        "attendance_rate": round((today_attendance / total_students * 100) if total_students > 0 else 0, 2)
    })

def get_failed_attempts_stats():
    """Get statistics on failed recognition attempts"""
    if not os.path.exists(FAILED_ATTEMPTS_FILE):
        return {"total": 0, "reasons": {}, "suspicious_count": 0}
    
    with open(FAILED_ATTEMPTS_FILE, "r") as f:
        attempts = json.load(f)
    
    # Count by reason
    reasons = {}
    total = 0
    suspicious = 0
    
    for key, attempt_list in attempts.items():
        if key.startswith("success_"):
            continue
        
        for attempt in attempt_list:
            total += 1
            reason = attempt.get("reason", "unknown")
            reasons[reason] = reasons.get(reason, 0) + 1
        
        # Check if suspicious
        if len(attempt_list) > 10:
            suspicious += 1
    
    return {
        "total": total,
        "reasons": reasons,
        "suspicious_count": suspicious
    }

# -------- Add student (form) --------
@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "GET":
        return render_template("add_student.html")
    # POST: save student metadata and return student_id
    data = request.form
    name = data.get("name","").strip()
    roll = data.get("roll","").strip()
    cls = data.get("class","").strip()
    sec = data.get("sec","").strip()
    reg_no = data.get("reg_no","").strip()
    if not name:
        return jsonify({"error":"name required"}), 400
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.datetime.utcnow().isoformat()
    c.execute("INSERT INTO students (name, roll, class, section, reg_no, created_at) VALUES (?, ?, ?, ?, ?, ?)",
              (name, roll, cls, sec, reg_no, now))
    sid = c.lastrowid
    conn.commit()
    conn.close()
    # create dataset folder for this student
    os.makedirs(os.path.join(DATASET_DIR, str(sid)), exist_ok=True)
    return jsonify({"student_id": sid})

# -------- Upload face images (after capture) --------
@app.route("/upload_face", methods=["POST"])
def upload_face():
    student_id = request.form.get("student_id")
    if not student_id:
        return jsonify({"error":"student_id required"}), 400
    files = request.files.getlist("images[]")
    saved = 0
    folder = os.path.join(DATASET_DIR, student_id)
    if not os.path.isdir(folder):
        os.makedirs(folder, exist_ok=True)
    for f in files:
        try:
            fname = f"{datetime.datetime.utcnow().timestamp():.6f}_{saved}.jpg"
            path = os.path.join(folder, fname)
            f.save(path)
            saved += 1
        except Exception as e:
            app.logger.error("save error: %s", e)
    return jsonify({"saved": saved})

# -------- Train model (start background thread) --------
@app.route("/train_model", methods=["GET"])
def train_model_route():
    # if already running, respond accordingly
    status = read_train_status()
    if status.get("running"):
        return jsonify({"status":"already_running"}), 202
    # reset status
    write_train_status({"running": True, "progress": 0, "message": "Starting training"})
    # start background thread
    t = threading.Thread(target=train_model_background, args=(DATASET_DIR, lambda p,m: write_train_status({"running": True, "progress": p, "message": m})))
    t.daemon = True
    t.start()
    return jsonify({"status":"started"}), 202

# -------- Train progress (polling) --------
@app.route("/train_status", methods=["GET"])
def train_status():
    return jsonify(read_train_status())

# -------- Mark attendance page --------
@app.route("/mark_attendance", methods=["GET"])
def mark_attendance_page():
    return render_template("mark_attendance.html")

# -------- Analytics page --------
@app.route("/analytics_page", methods=["GET"])
def analytics_page():
    return render_template("analytics.html")

# -------- Recognize face endpoint (POST image) with liveness & anti-proxy --------
@app.route("/recognize_face", methods=["POST"])
def recognize_face():
    # Multi-frame liveness detection
    frames = request.files.getlist("frames")
    
    if frames and len(frames) >= 3:
        # Process multiple frames for liveness verification
        predictions = []
        embeddings = []
        
        for frame in frames:
            try:
                frame.stream.seek(0)
                emb = extract_embedding_for_image(frame.stream)
                if emb is not None:
                    embeddings.append(emb)
                    # Make prediction on this frame
                    from model import load_model_if_exists, predict_with_model
                    clf = load_model_if_exists()
                    if clf:
                        pred_label, conf = predict_with_model(clf, emb)
                        if conf >= 0.6:  # Lower threshold for individual frames
                            predictions.append((pred_label, conf))
            except Exception as e:
                app.logger.error(f"Frame processing error: {e}")
                continue
        
        # Liveness check: Verify consistency across frames
        if len(predictions) >= 2:
            pred_labels = [p[0] for p in predictions]
            # All frames should predict same person
            if len(set(pred_labels)) > 1:
                log_failed_attempt(None, "inconsistent_multi_frame")
                return jsonify({"recognized": False, "error": "Liveness check failed: Inconsistent identity"}), 200
            
            # Use the highest confidence prediction
            best_pred = max(predictions, key=lambda x: x[1])
            pred_label, conf = best_pred
        elif len(embeddings) > 0:
            # Fall back to single frame if multi-frame failed
            emb = embeddings[-1]
            from model import load_model_if_exists, predict_with_model
            clf = load_model_if_exists()
            if clf is None:
                return jsonify({"recognized": False, "error": "model not trained"}), 200
            pred_label, conf = predict_with_model(clf, emb)
        else:
            log_failed_attempt(None, "no_face_detected")
            return jsonify({"recognized": False, "error": "no face detected in frames"}), 200
    
    elif "image" in request.files:
        # Single frame fallback (less secure)
        img_file = request.files["image"]
        try:
            emb = extract_embedding_for_image(img_file.stream)
            if emb is None:
                log_failed_attempt(None, "no_face_detected")
                return jsonify({"recognized": False, "error": "no face detected"}), 200
            
            from model import load_model_if_exists, predict_with_model
            clf = load_model_if_exists()
            if clf is None:
                return jsonify({"recognized": False, "error": "model not trained"}), 200
            pred_label, conf = predict_with_model(clf, emb)
        except Exception as e:
            app.logger.exception("Image processing error")
            log_failed_attempt(None, "system_error")
            return jsonify({"recognized": False, "error": str(e)}), 500
    else:
        return jsonify({"recognized": False, "error": "no image uploaded"}), 400
    
    try:
        
        # threshold confidence - balanced at 0.65 for good accuracy
        if conf < 0.65:
            log_failed_attempt(None, "low_confidence", conf)
            return jsonify({"recognized": False, "confidence": float(conf), "message": "Low confidence - not recognized"}), 200
        
        # Check for duplicate attendance (within last 5 minutes)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        five_min_ago = (datetime.datetime.utcnow() - datetime.timedelta(minutes=5)).isoformat()
        c.execute("SELECT COUNT(*) FROM attendance WHERE student_id=? AND timestamp > ?", (int(pred_label), five_min_ago))
        if c.fetchone()[0] > 0:
            conn.close()
            return jsonify({"recognized": False, "error": "duplicate_attendance", "message": "Attendance already marked recently"}), 200
        
        # Check for suspicious activity (too many attempts)
        if is_suspicious_activity(pred_label):
            conn.close()
            return jsonify({"recognized": False, "error": "suspicious_activity", "message": "Too many attempts. Please try again later."}), 429
        
        # find student name
        c.execute("SELECT name FROM students WHERE id=?", (int(pred_label),))
        row = c.fetchone()
        name = row[0] if row else "Unknown"
        
        # save attendance record with timestamp and confidence
        ts = datetime.datetime.utcnow().isoformat()
        c.execute("INSERT INTO attendance (student_id, name, timestamp) VALUES (?, ?, ?)", (int(pred_label), name, ts))
        conn.commit()
        conn.close()
        
        # Log successful recognition
        log_successful_attempt(pred_label, conf)
        
        return jsonify({"recognized": True, "student_id": int(pred_label), "name": name, "confidence": float(conf)}), 200
    except Exception as e:
        app.logger.exception("recognize error")
        log_failed_attempt(None, "system_error")
        return jsonify({"recognized": False, "error": str(e)}), 500

# -------- Attendance records & filters --------
@app.route("/attendance_record", methods=["GET"])
def attendance_record():
    period = request.args.get("period", "all")  # all, daily, weekly, monthly
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    q = "SELECT id, student_id, name, timestamp FROM attendance"
    params = ()
    if period == "daily":
        today = datetime.date.today().isoformat()
        q += " WHERE date(timestamp) = ?"
        params = (today,)
    elif period == "weekly":
        start = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
        q += " WHERE date(timestamp) >= ?"
        params = (start,)
    elif period == "monthly":
        start = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
        q += " WHERE date(timestamp) >= ?"
        params = (start,)
    q += " ORDER BY timestamp DESC LIMIT 5000"
    c.execute(q, params)
    rows = c.fetchall()
    conn.close()
    return render_template("attendance_record.html", records=rows, period=period)

# -------- CSV download --------
@app.route("/download_csv", methods=["GET"])
def download_csv():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, student_id, name, timestamp FROM attendance ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()
    output = io.StringIO()
    output.write("id,student_id,name,timestamp\n")
    for r in rows:
        output.write(f'{r[0]},{r[1]},{r[2]},{r[3]}\n')
    mem = io.BytesIO()
    mem.write(output.getvalue().encode("utf-8"))
    mem.seek(0)
    return send_file(mem, as_attachment=True, download_name="attendance.csv", mimetype="text/csv")

# -------- Students API for listing/editing --------
@app.route("/students", methods=["GET"])
def students_list():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, roll, class, section, reg_no, created_at FROM students ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    data = [ {"id":r[0],"name":r[1],"roll":r[2],"class":r[3],"section":r[4],"reg_no":r[5],"created_at":r[6]} for r in rows ]
    return jsonify({"students": data})

@app.route("/students/<int:sid>", methods=["DELETE"])
def delete_student(sid):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM students WHERE id=?", (sid,))
    c.execute("DELETE FROM attendance WHERE student_id=?", (sid,))
    conn.commit()
    conn.close()
    # also delete dataset folder
    folder = os.path.join(DATASET_DIR, str(sid))
    if os.path.isdir(folder):
        import shutil
        shutil.rmtree(folder, ignore_errors=True)
    return jsonify({"deleted": True})

# ---------------- run ------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5001)