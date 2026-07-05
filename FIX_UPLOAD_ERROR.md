# 🔧 Fix APK Upload Error

## Problem
The frontend was hardcoded to `http://localhost:5000` which doesn't work on your deployed server at `http://62.72.13.17:5000`.

## What Was Fixed

### 1. Frontend API URL (app.js)
**Before:**
```javascript
const API_BASE = 'http://localhost:5000/api';
```

**After:**
```javascript
const API_BASE = window.location.origin + '/api';
```

This auto-detects the server URL whether it's localhost or your VPS IP.

### 2. noVNC Live Screen URL (app.js)
**Before:**
```javascript
iframe.src = 'http://localhost:6080';
```

**After:**
```javascript
const NOVNC_URL = window.location.protocol + '//' + window.location.hostname + ':6080';
iframe.src = `${NOVNC_URL}`;
```

### 3. Backend File Upload Configuration (app.py)
Added proper file upload limits and error handling:
```python
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max
```

---

## 🚀 How to Update Your Server

### Option 1: Using Git (Recommended)

```bash
# SSH to your VPS
ssh root@62.72.13.17

# Go to project directory
cd /var/www/ai-platform

# Pull latest changes
git pull

# Restart Flask backend
sudo supervisorctl restart ai-platform

# Clear browser cache and reload
# Or use Ctrl+Shift+R in browser
```

### Option 2: Manual File Upload

#### Upload these 2 files to your server:
1. `frontend/app.js` (updated)
2. `backend/app.py` (updated)

#### Via SCP from Windows:
```powershell
# From your project directory
scp frontend/app.js root@62.72.13.17:/var/www/ai-platform/frontend/
scp backend/app.py root@62.72.13.17:/var/www/ai-platform/backend/
```

#### Then restart backend:
```bash
ssh root@62.72.13.17
sudo supervisorctl restart ai-platform
```

### Option 3: Direct File Edit on Server

```bash
# SSH to VPS
ssh root@62.72.13.17

# Edit frontend
nano /var/www/ai-platform/frontend/app.js
# Change line 1 from:
#   const API_BASE = 'http://localhost:5000/api';
# To:
#   const API_BASE = window.location.origin + '/api';

# Add after line 1:
#   const NOVNC_URL = window.location.protocol + '//' + window.location.hostname + ':6080';

# Then replace all 'http://localhost:6080' with template literal using NOVNC_URL

# Save with Ctrl+O, exit with Ctrl+X

# Edit backend
nano /var/www/ai-platform/backend/app.py
# Add after line 11 (after CORS):
#   app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024
#   app.config['UPLOAD_FOLDER'] = 'apps'

# Save and exit

# Restart backend
sudo supervisorctl restart ai-platform
```

---

## ✅ Test After Update

1. **Clear browser cache**: Press `Ctrl + Shift + R` or `Ctrl + F5`
2. **Go to**: `http://62.72.13.17:5000`
3. **Click "Mobile Testing"**
4. **Upload an APK file**
5. **Should work now!** ✅

---

## 🔍 If Still Not Working

### Check Backend Logs:
```bash
ssh root@62.72.13.17
sudo tail -f /var/log/ai-platform.err.log
```

### Check if Backend is Running:
```bash
sudo supervisorctl status ai-platform
```

### Restart Backend:
```bash
sudo supervisorctl restart ai-platform
```

### Check Port 6080 (noVNC):
```bash
docker ps
# Should see android-emulator container with port 6080
```

### Test API Directly:
```bash
# From your local machine
curl http://62.72.13.17:5000/api/health
```

Should return:
```json
{
  "message": "AI Test Platform API",
  "version": "1.0.0",
  "status": "healthy"
}
```

---

## 🎯 What to Expect After Fix

1. **Upload APK** → Should upload successfully
2. **See "APK uploaded successfully!"** message
3. **App launches automatically** on Android emulator
4. **Live screen appears** on right side (http://62.72.13.17:6080)
5. **Write test instructions** → Should work
6. **Click "Run & Watch Live"** → Test executes

---

## 💡 Additional Notes

### If Port 6080 is Blocked by Firewall:
```bash
ssh root@62.72.13.17
sudo ufw allow 6080/tcp
sudo ufw reload
```

### If Docker Container Not Running:
```bash
cd /var/www/ai-platform
docker-compose up -d
docker-compose logs -f android-emulator
```

Wait 3-5 minutes for Android to boot.

### Large APK Files (>100MB):
If uploading very large APK files (>200MB), you may need to increase Nginx upload limit:

```bash
sudo nano /etc/nginx/nginx.conf
```

Add inside `http` block:
```nginx
client_max_body_size 500M;
```

Then restart Nginx:
```bash
sudo systemctl restart nginx
```

---

**🎉 After these changes, your APK upload should work perfectly!**
