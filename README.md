# 🤖 AI Test Automation Platform

## Like Autosana, but yours! 🚀

### ✨ Features

✅ **AI-Powered Test Creation** - Write tests in plain English  
✅ **Live Mobile Testing** - See tests run on Android in real-time  
✅ **Auto-Launch Apps** - Upload APK → App starts automatically  
✅ **Real-Time Execution** - Watch every step as it happens  
✅ **Step Preview** - See parsed actions before running  
✅ **Professional UI** - Clean, modern interface  
✅ **PostgreSQL Database** - Store all test data  
✅ **Video Recording** - Record every test run  

---

## 🎯 Quick Start

### 1. Start Docker (Android Emulator)
```bash
docker-compose up -d
```
Wait 2-3 minutes for Android to boot

### 2. Start Backend
```bash
cd backend
python app.py
```

### 3. Open Platform
```
http://localhost:5000
```

### 4. Test Your App!
1. Click "Mobile Testing"
2. Upload your APK
3. Watch it launch automatically! 📱
4. Write test in English
5. Click "Preview Steps" to see what AI understood
6. Click "Run & Watch Live" to execute!

---

## 📝 Write Tests in Plain English

### Example:
```
1. Open the app
2. Click login button  
3. Enter email: test@example.com
4. Enter password: Test@123
5. Click submit button
6. Verify welcome screen appears
```

### AI Converts to Appium:
```python
element = driver.find_element(AppiumBy.XPATH, 
    "//android.widget.Button[contains(@text, 'login')]")
element.click()

element = driver.find_element(AppiumBy.XPATH,
    "//android.widget.EditText[contains(@hint, 'email')]")
element.send_keys('test@example.com')
```

---

**Built with ❤️ for seamless mobile testing**
