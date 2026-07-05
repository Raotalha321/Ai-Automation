# Setup Instructions - AI Test Automation Platform with Live Mobile Testing

## 🚀 Quick Start Guide

### Prerequisites
1. **Docker Desktop** installed
2. **Python 3.8+** installed
3. **Git** installed

---

## Step 1: Install Docker Desktop

### Windows:
1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop
2. Install and restart your computer
3. Open Docker Desktop and wait for it to start

### Verify Docker Installation:
```bash
docker --version
docker-compose --version
```

---

## Step 2: Start Android Emulator

```bash
# Navigate to project directory
cd C:\Users\RaoTalha\Desktop\Tools\Appium\ai_platform

# Start Docker containers
docker-compose up -d

# Check if containers are running
docker ps
```

You should see the `android-emulator` container running.

**Wait 2-3 minutes** for the Android emulator to fully boot up.

---

## Step 3: Verify Android Emulator

### Check if emulator is ready:
```bash
# Check emulator status
docker logs android-emulator
```

### Access live screen:
Open in browser: `http://localhost:6080`

You should see: **📱 Android emulator screen!**

---

## Step 4: Install Python Dependencies

```bash
# Navigate to backend
cd backend

# Install dependencies
pip install flask flask-cors appium-python-client selenium werkzeug
```

---

## Step 5: Start Backend Server

```bash
# In backend directory
python app.py
```

You should see:
```
Server starting...
Open your browser and go to:
   >> http://localhost:5000
```

---

## Step 6: Access Your Platform

Open in browser: **http://localhost:5000**

You should see your AI Test Automation Platform! 🎉

---

## 📱 How to Use Mobile Testing

### 1. Navigate to Mobile Testing
- Click **"Mobile Testing"** in the sidebar

### 2. Upload APK
- Click the upload area
- Select your `.apk` file
- Wait for upload to complete

### 3. Write Test Instructions
Enter your test in plain English:
```
1. Click login button
2. Enter email: test@example.com  
3. Enter password: Test@123
4. Click submit button
5. Verify welcome screen appears
```

### 4. Run & Watch Live
- Click **"Run & Watch Live"** button
- **Live Android screen appears** on the right side
- Watch your test execute in real-time! 📱

---

## 🎯 What Your Clients See

```
┌─────────────────────────────────────────┐
│  Your Website (localhost:5000)          │
│                                         │
│  [Upload APK]  ✅ myapp.apk             │
│  [Test Instructions]                    │
│  [▶️ Run & Watch Live]                  │
│                                         │
│  ┌──────────────────────────────┐      │
│  │   📱 LIVE ANDROID SCREEN     │      │
│  │                              │      │
│  │   [App running in real-time] │      │
│  │                              │      │
│  │   Clients watch:             │      │
│  │   - App opens                │      │
│  │   - Buttons clicked          │      │
│  │   - Forms filled             │      │
│  │   - Everything live!         │      │
│  │                              │      │
│  └──────────────────────────────┘      │
└─────────────────────────────────────────┘
```

---

## 🔧 Troubleshooting

### Docker container not starting?
```bash
# Check Docker is running
docker ps

# Restart containers
docker-compose down
docker-compose up -d
```

### Can't access http://localhost:6080?
```bash
# Check if port is exposed
docker port android-emulator

# Should show: 6080/tcp -> 0.0.0.0:6080
```

### Emulator not loading?
Wait 3-5 minutes for first boot. Check logs:
```bash
docker logs -f android-emulator
```

### Backend errors?
Make sure all dependencies are installed:
```bash
pip install flask flask-cors appium-python-client selenium werkzeug
```

---

## 📊 Ports Used

| Service | Port | URL |
|---------|------|-----|
| Flask Backend | 5000 | http://localhost:5000 |
| Android Screen (noVNC) | 6080 | http://localhost:6080 |
| Appium Server | 4723 | http://localhost:4723 |
| ADB | 5554 | - |

---

## 🎬 Testing Without APK

To test the setup without an APK:

1. The emulator has built-in apps
2. Access: http://localhost:6080
3. You should see Android home screen
4. Try clicking around to test

---

## 🌐 Deploy to Production

### Option 1: Deploy on DigitalOcean
```bash
# Create a droplet (4GB RAM recommended)
# Install Docker
# Clone your repo
# Run docker-compose up -d
# Access via: http://your-ip:6080
```

### Option 2: Deploy on AWS EC2
Similar to DigitalOcean, use EC2 instance with 4GB RAM.

### Option 3: Deploy on Heroku
Use Heroku with Docker support.

---

## 💰 Estimated Costs

### Self-Hosted (Docker-Android)
- DigitalOcean: $20/month (4GB RAM droplet)
- AWS EC2: $25-40/month (t3.medium)
- Google Cloud: Similar pricing

### Cloud Services (Alternative)
- BrowserStack: $29/month
- LambdaTest: $15/month
- AWS Device Farm: Pay-per-use

---

## 🚀 Next Steps

1. ✅ Test with a sample APK
2. ✅ Integrate AI for instruction parsing
3. ✅ Add video recording
4. ✅ Set up PostgreSQL database
5. ✅ Deploy to production server

---

## 🆘 Need Help?

### Common Issues:

**"Cannot upload APK"**
- Check backend is running
- Check apps folder exists
- Verify file is .apk format

**"Live screen not showing"**
- Wait 2-3 minutes for emulator boot
- Check http://localhost:6080 directly
- Restart Docker container

**"Test not running"**
- Check Appium is running: http://localhost:4723
- Verify APK is uploaded
- Check backend logs

---

## 📧 Support

For issues, check:
- Docker logs: `docker logs android-emulator`
- Backend logs: Check terminal where you ran `python app.py`
- Browser console: Press F12 in browser

---

**You're all set! 🎉**

Your clients can now upload APKs and watch tests run live on Android! 📱✨
