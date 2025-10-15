# 🔧 Environment Configuration Guide

## 📋 Quick Setup

### **Step 1: Create .env file**

Copy the example file:
```bash
copy .env.example .env
```

Or manually:
1. Duplicate `.env.example`
2. Rename to `.env`
3. Update values as needed

---

## 🎯 What's New in Updated .env.example

### **Added Sections:**

#### **1. MySQL Database Configuration**
```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=exam_system
```

#### **2. NLP & AI Settings**
```env
OLLAMA_TIMEOUT=180
NLP_ENABLE=True
SPACY_MODEL=en_core_web_sm
```

#### **3. Security Settings**
```env
SESSION_TIMEOUT=3600
RATE_LIMIT_ENABLE=True
MIN_PASSWORD_LENGTH=6
```

#### **4. Monitoring Settings**
```env
FACE_DETECTION_ENABLE=True
AUDIO_MONITORING_ENABLE=True
AUTO_SAVE_RECORDINGS=True
```

#### **5. Application Settings**
```env
HOST=0.0.0.0
PORT=5000
TIMEZONE=Asia/Kolkata
LOG_LEVEL=INFO
```

---

## 🔑 Important Values to Update

### **For Production:**

1. **SECRET_KEY** - Generate a secure key:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **MYSQL_PASSWORD** - Set MySQL root password (if configured)

3. **DEBUG** - Set to `False`

4. **FLASK_ENV** - Set to `production`

5. **SESSION_COOKIE_SECURE** - Set to `True` (if using HTTPS)

---

## 📧 Email Configuration

### **Your Current Settings:**
```env
SENDER_EMAIL=delightcherubino@gmail.com
SENDER_PASSWORD=nrzsdmfslsicsgxt
ADMIN_EMAIL=953623243023@ritrjpm.ac.in
```

### **Gmail App Password:**
If not working:
1. Go to: https://myaccount.google.com/apppasswords
2. Generate new app password
3. Update `SENDER_PASSWORD`

---

## 🗄️ MySQL Configuration

### **Default XAMPP Settings:**
```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=       # Empty by default
MYSQL_DATABASE=exam_system
```

### **If you set MySQL password in XAMPP:**
```env
MYSQL_PASSWORD=your_mysql_password_here
```

---

## 🤖 AI Configuration

### **Ollama Settings:**
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3:latest
OLLAMA_TIMEOUT=180  # 3 minutes
```

### **NLP Settings:**
```env
NLP_ENABLE=True
SPACY_MODEL=en_core_web_sm
```

---

## 📁 File Storage Paths

### **Default Paths (Leave Empty):**
```env
VIDEO_RECORDING_DIR=
AUDIO_RECORDING_DIR=
PDF_REPORTS_DIR=
SNAPSHOTS_DIR=
```

### **Custom Paths (Optional):**
```env
VIDEO_RECORDING_DIR=C:/exam_recordings/video
AUDIO_RECORDING_DIR=C:/exam_recordings/audio
PDF_REPORTS_DIR=C:/exam_recordings/reports
```

---

## 🔒 Security Best Practices

### **Development:**
- ✅ `DEBUG=True`
- ✅ `SESSION_COOKIE_SECURE=False`
- ✅ `FLASK_ENV=development`

### **Production:**
- ✅ `DEBUG=False`
- ✅ `SESSION_COOKIE_SECURE=True`
- ✅ `FLASK_ENV=production`
- ✅ Strong `SECRET_KEY`
- ✅ Set `MYSQL_PASSWORD`
- ✅ Enable rate limiting
- ✅ Review all security settings

---

## 🧪 Testing Configuration

### **Mock Services (for testing without dependencies):**
```env
MOCK_OLLAMA=True   # Mock AI service
MOCK_EMAIL=True    # Mock email sending
TESTING=True       # Enable test mode
```

---

## 🌍 Timezone Settings

### **India:**
```env
TIMEZONE=Asia/Kolkata
```

### **Other Timezones:**
```env
TIMEZONE=America/New_York
TIMEZONE=Europe/London
TIMEZONE=Asia/Tokyo
```

---

## 📊 Monitoring Thresholds

### **Face Detection:**
```env
FACE_DETECTION_INTERVAL=2        # Check every 2 seconds
SUSPICIOUS_MOVEMENT_THRESHOLD=3  # Flag after 3 detections
MULTIPLE_FACES_THRESHOLD=2       # Flag if >1 face
NO_FACE_TIMEOUT=10              # Flag after 10s no face
```

### **Audio Monitoring:**
```env
AUDIO_MONITORING_ENABLE=True
SUSPICIOUS_AUDIO_THRESHOLD=0.7  # 0.0-1.0 sensitivity
```

---

## 🚀 Quick Reference

### **Minimal Required Settings:**
```env
SECRET_KEY=your_secret_key
MYSQL_DATABASE=exam_system
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
ADMIN_EMAIL=admin@example.com
```

### **Full Production Settings:**
```env
# Flask
FLASK_ENV=production
DEBUG=False
SECRET_KEY=<generated_secure_key>

# MySQL
MYSQL_PASSWORD=<your_mysql_password>

# Email
SENDER_EMAIL=<your_email>
SENDER_PASSWORD=<app_password>

# Security
SESSION_COOKIE_SECURE=True
RATE_LIMIT_ENABLE=True

# AI
OLLAMA_ENABLE=True
NLP_ENABLE=True
```

---

## ✅ Verification

### **Check if .env is loaded:**
```python
from dotenv import load_dotenv
import os

load_dotenv()
print("MySQL DB:", os.getenv('MYSQL_DATABASE'))
print("Email:", os.getenv('SENDER_EMAIL'))
print("Ollama:", os.getenv('OLLAMA_BASE_URL'))
```

### **Test MySQL connection:**
```python
from mysql_config import get_mysql_connection
conn = get_mysql_connection()
if conn:
    print("✅ MySQL connected!")
    conn.close()
```

---

## 🐛 Troubleshooting

### **Issue: Environment variables not loading**
```
Solution:
1. Ensure .env file exists in root directory
2. Check file name is exactly .env (not .env.txt)
3. Restart application after changes
4. Verify with: print(os.getenv('MYSQL_DATABASE'))
```

### **Issue: MySQL connection failed**
```
Solution:
1. Check XAMPP MySQL is running
2. Verify MYSQL_PASSWORD is correct
3. Test connection: python test_mysql_connection.py
```

### **Issue: Email not sending**
```
Solution:
1. Use Gmail App Password (not regular password)
2. Enable "Less secure app access" if needed
3. Check SENDER_PASSWORD is correct
4. Test SMTP connection
```

---

## 📝 Summary

**Updated .env.example includes:**
- ✅ MySQL database configuration
- ✅ NLP & AI settings
- ✅ Enhanced security options
- ✅ Monitoring configuration
- ✅ File storage paths
- ✅ Logging settings
- ✅ Production guidelines
- ✅ 90+ configuration options

**Next Steps:**
1. Copy `.env.example` to `.env`
2. Update critical values (SECRET_KEY, passwords)
3. Test configuration
4. Start application

---

**Last Updated:** October 15, 2025  
**Status:** ✅ Comprehensive and Production-Ready
