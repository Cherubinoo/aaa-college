# Migration Guide - Updated System

## Quick Start (5 minutes)

### Step 1: Install New Dependency
```bash
pip install python-dotenv
```

### Step 2: Configure Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit .env with your actual credentials
# On Windows, you can use notepad
notepad .env
```

### Step 3: Update .env File
Open `.env` and fill in your credentials:

```env
# Email Configuration
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password_here
ADMIN_EMAIL=admin_email@example.com
```

**For Gmail:**
1. Go to Google Account Settings
2. Security → 2-Step Verification
3. App Passwords → Generate new password
4. Use that password in `.env`

### Step 4: Run the Application
```bash
python app.py
```

---

## What Changed?

### 🔐 Security Improvements
- **Credentials:** Now stored in `.env` file (not in code)
- **Code Execution:** Added validation to prevent injection attacks
- **Input Validation:** All user inputs are now validated

### 📁 Path Handling
- **Portable Paths:** Works on Windows, Mac, and Linux
- **Relative Paths:** No more hardcoded absolute paths
- **Auto-creation:** Directories are created automatically

### 🧵 Stability
- **Thread Safety:** Fixed race conditions in monitoring
- **Memory Limits:** Prevents memory overflow in long sessions
- **Log Rotation:** Automatically manages large log files

---

## File Structure Changes

### New Files
```
project/
├── .env                    # Your credentials (DO NOT COMMIT)
├── .env.example           # Template for credentials
├── FIXES_APPLIED.md       # Detailed fix documentation
└── MIGRATION_GUIDE.md     # This file
```

### Updated Files
```
project/
├── app.py                 # Security fixes, thread safety
├── .gitignore            # Added .env, logs, recordings
├── compiler/
│   ├── requirements.txt   # Added python-dotenv
│   ├── exam_analysis.py  # Environment variables
│   ├── video_processing.py  # Path fixes
│   ├── audio_processing.py  # Path fixes
│   └── advanced_audio_analyzer.py  # Buffer optimization
```

---

## Compatibility

### ✅ Backward Compatible
- All existing features work the same
- API endpoints unchanged
- Database/file formats unchanged

### ⚠️ Required Changes
Only one thing is required:
```bash
pip install python-dotenv
```

---

## Common Issues & Solutions

### Problem: "Module 'dotenv' not found"
```bash
Solution: pip install python-dotenv
```

### Problem: "Email configuration incomplete"
```bash
Solution: Check your .env file has all required fields:
- SENDER_EMAIL
- SENDER_PASSWORD  
- ADMIN_EMAIL
```

### Problem: Recordings not saving
```bash
Solution: 
1. Check directory permissions
2. Directories are auto-created in: compiler/recordings/
3. Check console for error messages
```

### Problem: Old absolute paths still referenced
```bash
Solution: 
All paths are now relative. If you customized paths,
update them in your configuration to be relative paths.
```

---

## Verifying the Installation

### 1. Check Dependencies
```bash
pip list | grep dotenv
# Should show: python-dotenv  1.0.0 (or higher)
```

### 2. Check .env File
```bash
# On Windows
type .env

# On Mac/Linux  
cat .env

# Should show your configuration (not the example values)
```

### 3. Test the Application
```bash
python app.py

# Should start without errors
# Check console for: "Email configuration incomplete" warning
# If you see it, your .env needs to be configured
```

### 4. Test Email (Optional)
Access: `http://localhost:5000/api/test_email`
- Login as developer (dev/dev123)
- Should send test email if configured correctly

---

## Rolling Back (If Needed)

If you need to revert changes:

### Option 1: Git Revert
```bash
git log --oneline
# Find commit before changes
git revert <commit-hash>
```

### Option 2: Manual Revert
The old credentials were:
- Email: delightcherubino@gmail.com  
- Password: rduh gorf ynvv qsts
- Admin: 953623243023@ritrjpm.ac.in

**Note:** For security, consider changing these credentials after the system is stable.

---

## Performance Expectations

### Before Fixes
- Memory usage grows unbounded
- Log files grow to 7.5MB+
- Potential crashes on long sessions

### After Fixes
- Memory usage stable (fixed buffers)
- Logs auto-rotate at 10MB
- Stable for extended sessions

---

## Security Checklist

After migration, verify:

- [ ] `.env` file exists and has your credentials
- [ ] `.env` is in `.gitignore` (already done)
- [ ] No credentials in source code (already done)
- [ ] Application starts successfully
- [ ] Recordings save to correct location
- [ ] Email test works (if configured)

---

## Next Steps

1. **Test All Features:**
   - Login (developer and candidate)
   - Start exam monitoring
   - Complete an exam
   - Check recordings are saved

2. **Monitor Logs:**
   - Check console for warnings
   - Verify no error messages
   - Confirm log rotation works

3. **Production Deployment:**
   - Use strong `SECRET_KEY` in `.env`
   - Secure your `.env` file (600 permissions)
   - Regular backups of recordings
   - Monitor disk space for logs

---

## Getting Help

### Error Messages
Most errors now include helpful messages. Check:
1. Console output for error details
2. `FIXES_APPLIED.md` for troubleshooting section
3. Log files for detailed traces

### Common Error Patterns

**"No module named 'dotenv'"**
→ Run: `pip install python-dotenv`

**"Email configuration incomplete"**
→ Edit `.env` file with credentials

**"Permission denied"**
→ Check file/directory permissions

**"Path not found"**
→ Paths are now relative, check working directory

---

## Support & Contact

For issues specific to these fixes:
1. Check `FIXES_APPLIED.md` documentation
2. Review error messages in console
3. Verify `.env` configuration
4. Check file permissions

---

**Migration Complete! 🎉**

Your system is now more secure, stable, and portable.
