# TESS - Network Setup Guide
## Person 5 (Analytics) & Person 4 (Frontend) on Different PCs

### 🌐 Current Setup

**Server PC (Where Backend is Running):**
- IP Address: `192.168.0.217`
- Backend (Person 5): Running on port 5000
- Server accessible at: `http://192.168.0.217:5000`

---

## 📋 Setup Instructions

### **Option 1: Access Complete System from Another PC**
*Best for testing the complete integrated system*

**On Another PC (Same Network):**

1. **Open a web browser** (Chrome, Firefox, Edge)

2. **Access Main Dashboard:**
   ```
   http://192.168.0.217:5000/
   ```

3. **Access Analytics Dashboard:**
   ```
   http://192.168.0.217:5000/analytics
   ```

**That's it!** The frontend and analytics will communicate automatically through the backend.

---

### **Option 2: Separate Frontend on Another PC**
*For development where Person 4 wants to work independently*

#### **Step 1: On Server PC (Backend - Person 5)**

Already configured! The backend is running on `0.0.0.0:5000` which allows network access.

#### **Step 2: Copy Frontend Files to Other PC**

Copy the entire `frontend` folder to the other PC:
```
e:\testing\team-chaos\frontend\
├── index.html
├── analytics.html
├── css/
│   ├── style.css
│   └── analytics.css
└── js/
    ├── script.js
    └── analytics.js
```

#### **Step 3: Update API URLs on Frontend PC**

**Edit `frontend/js/script.js`:**
```javascript
// Change line 7 from:
const API_BASE_URL = 'http://localhost:5000/api';

// To:
const API_BASE_URL = 'http://192.168.0.217:5000/api';
```

**Edit `frontend/js/analytics.js`:**
```javascript
// Change line 7 from:
const API_BASE_URL = 'http://localhost:5000/api';

// To:
const API_BASE_URL = 'http://192.168.0.217:5000/api';
```

#### **Step 4: Serve Frontend Files**

**Option A: Using Python (Simple HTTP Server)**
```bash
cd E:\testing\team-chaos\frontend
python -m http.server 8080
```
Then access: `http://localhost:8080/`

**Option B: Using Node.js (http-server)**
```bash
cd E:\testing\team-chaos\frontend
npx http-server -p 8080
```

**Option C: Using VS Code Live Server**
1. Install "Live Server" extension in VS Code
2. Right-click on `index.html` or `analytics.html`
3. Select "Open with Live Server"

---

## 🔥 Firewall Configuration

**On Server PC (192.168.0.217):**

### Windows Firewall:
```powershell
# Allow port 5000 for Flask
New-NetFirewallRule -DisplayName "TESS Flask Server" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

Or manually:
1. Open **Windows Defender Firewall**
2. Click **Advanced settings**
3. Click **Inbound Rules** → **New Rule**
4. Select **Port** → Next
5. Enter port **5000** → Next
6. Allow the connection → Next
7. Apply to all profiles → Next
8. Name: "TESS Flask Server" → Finish

---

## 🧪 Testing Connection

### **From Another PC:**

**Test API Connection:**
```bash
curl http://192.168.0.217:5000/api
```

**Or open in browser:**
```
http://192.168.0.217:5000/api/analytics/overview
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "total_students": 50,
    "average_attendance": 73.02,
    ...
  }
}
```

---

## 🔄 API Endpoints Available

All these work from any PC on the network:

```
# Analytics API (Person 5)
http://192.168.0.217:5000/api/analytics/overview
http://192.168.0.217:5000/api/analytics/student/{id}
http://192.168.0.217:5000/api/analytics/anomalies
http://192.168.0.217:5000/api/analytics/course/{id}
http://192.168.0.217:5000/api/analytics/reports/summary

# Main Dashboard (Person 4)
http://192.168.0.217:5000/
http://192.168.0.217:5000/analytics

# Static Assets
http://192.168.0.217:5000/css/style.css
http://192.168.0.217:5000/js/script.js
http://192.168.0.217:5000/js/analytics.js
```

---

## ⚙️ CORS Configuration

Already configured in `backend/src/main.py`:

```python
CORS(app, resources={
    r"/api/*": {
        "origins": ["*"],  # Allows all origins
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
```

To restrict to specific origins:
```python
"origins": ["http://192.168.0.217:8080", "http://localhost:8080"]
```

---

## 📱 Mobile Device Access

**Same WiFi Network:**
```
http://192.168.0.217:5000/
http://192.168.0.217:5000/analytics
```

---

## 🐛 Troubleshooting

### **Cannot Connect from Another PC**

1. **Check Server is Running:**
   ```
   Look for: Running on http://192.168.0.217:5000
   ```

2. **Ping Server PC:**
   ```bash
   ping 192.168.0.217
   ```

3. **Check Firewall:**
   - Temporarily disable Windows Firewall to test
   - If it works, add firewall rule (see above)

4. **Verify Network:**
   - Both PCs must be on same WiFi/LAN
   - Check router settings for device isolation

5. **Check IP Address:**
   ```bash
   ipconfig
   ```
   If IP changed, update configuration

### **CORS Errors**

If you see "blocked by CORS policy" in browser console:
- Ensure CORS is enabled in backend (already done)
- Try accessing backend directly first to verify it works

---

## 🎯 Quick Start for Demonstration

**Best approach for showing Person 4 & 5 integration:**

1. **Start Backend on Server PC:**
   ```bash
   cd E:\testing\team-chaos\backend
   python src/main.py
   ```

2. **From Demo PC (Same Network):**
   - Open browser
   - Go to: `http://192.168.0.217:5000/analytics`
   - Show live analytics dashboard
   - All API calls go to Person 5's backend

3. **Show Integration:**
   - Frontend (Person 4) makes API calls
   - Backend (Person 5) processes analytics
   - Real-time data updates every 30 seconds

---

## 📊 What Each Person Sees

**Person 5 (Analytics - Server PC):**
- Terminal showing API requests:
  ```
  127.0.0.1 - "GET /api/analytics/overview" 200
  192.168.0.x - "GET /api/analytics/anomalies" 200
  ```
- Real-time request logging
- Can monitor all API calls

**Person 4 (Frontend - Other PC):**
- Beautiful dashboard with charts
- Live statistics updates
- Interactive UI elements
- All data comes from Person 5's backend

---

## 🔒 Security Notes

**For Production:**
1. Enable proper authentication
2. Use HTTPS
3. Restrict CORS origins
4. Use environment variables for configuration
5. Implement rate limiting

**Current Setup (Development):**
- ✅ Good for local network demos
- ✅ Good for team development
- ⚠️ NOT for public internet
- ⚠️ No authentication required

---

## 📝 Configuration File Option

Create `frontend/config.js`:
```javascript
const CONFIG = {
    API_BASE_URL: 'http://192.168.0.217:5000/api',
    REFRESH_INTERVAL: 30000,
    STUDENT_ID: 'STU10001'
};
```

Then update scripts to use: `CONFIG.API_BASE_URL`

---

**Last Updated:** January 16, 2026  
**Server IP:** 192.168.0.217:5000  
**Status:** ✅ Ready for Network Access
