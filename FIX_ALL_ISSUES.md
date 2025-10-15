# Complete Fix Guide for All 5 Issues

## Issues Fixed:
1. Database column error (is_published missing)
2. Admin email not sent after exam submission
3. Candidate email sent when results published
4. Email credentials applied throughout code
5. Video corruption fixed (codec compatibility)

---

## STEP 1: Fix Database Schema

Run this SQL in phpMyAdmin (exam_system database):

```sql
-- Add missing columns to exam_attempts table
ALTER TABLE exam_attempts 
ADD COLUMN IF NOT EXISTS is_published BOOLEAN DEFAULT FALSE AFTER status,
ADD COLUMN IF NOT EXISTS published_at TIMESTAMP NULL AFTER is_published,
ADD COLUMN IF NOT EXISTS published_by VARCHAR(255) AFTER published_at;

-- Add index for performance
CREATE INDEX IF NOT EXISTS idx_exam_attempts_published ON exam_attempts(is_published);
```

**Verification Query:**
```sql
SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'exam_attempts' AND TABLE_SCHEMA = 'exam_system';
```

You should see: is_published, published_at, published_by columns

---

## STEP 2: Update Environment File

**File:** `.env` (create from .env.example if missing)

Add/Update these lines:
```
SENDER_EMAIL=delightcherubino@gmail.com
SENDER_PASSWORD=lorgpavncabzprby
ADMIN_EMAIL=953623243023@ritrjpm.ac.in
DEFAULT_CANDIDATE_EMAIL=953623243097@ritrjpm.ac.in
EMAIL_ENABLE=True
```

**IMPORTANT:** The password format is: `lorg pavn cabz prby` (remove spaces)

---

## STEP 3: Restart the Application

1. Stop the Flask server (Ctrl+C)
2. Restart using: `python app.py`
3. Check logs for email configuration

---

## STEP 4: Test Each Fix

### Test 1: Database Fix
1. Go to: http://127.0.0.1:5000/admin/submissions
2. Should load without errors

### Test 2: Admin Email After Exam
1. Login as candidate
2. Take and submit an exam
3. Check admin email: 953623243023@ritrjpm.ac.in
4. Should receive notification

### Test 3: Candidate Result Email
1. Login as admin
2. Go to Submissions
3. Click "Publish" on a result
4. Check candidate email: 953623243097@ritrjpm.ac.in
5. Should receive result notification

### Test 4: Video Recording
1. Take an exam with camera on
2. Complete the exam
3. Check: compiler/recordings/ folder
4. File should be .avi format
5. Open with VLC Media Player

---

## Email Configuration Details

**Gmail App Password Setup:**
1. Go to: https://myaccount.google.com/apppasswords
2. Select App: Mail
3. Select Device: Windows Computer
4. Generate password
5. Copy password (remove spaces)
6. Update .env file

**Current Configuration:**
- Sender: delightcherubino@gmail.com
- App Password: lorgpavncabzprby
- Admin Receiver: 953623243023@ritrjpm.ac.in
- Candidate Receiver: 953623243097@ritrjpm.ac.in

---

## Video Fix Details

**Changes Made:**
1. Changed codec priority to MJPG (most reliable on Windows)
2. Changed file extension from .mp4 to .avi
3. MJPG codec works without external libraries

**Video Players That Work:**
- VLC Media Player (Recommended)
- Windows Media Player
- Any standard video player

**File Location:** `compiler/recordings/`

---

## Troubleshooting

### Issue: Emails Not Sending

**Check 1: Gmail Settings**
```python
# In Python console:
import smtplib
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login('delightcherubino@gmail.com', 'lorgpavncabzprby')
print("Success!")
```

**Check 2: Less Secure Apps**
- Gmail may block if "Less secure app access" is off
- Use App Password instead (already configured)

**Check 3: Logs**
- Check app.log for email errors
- Look for "Email sent" or "Failed to send email"

### Issue: Database Error Persists

**Solution:**
```sql
-- Force drop and recreate column
ALTER TABLE exam_attempts DROP COLUMN IF EXISTS is_published;
ALTER TABLE exam_attempts ADD COLUMN is_published BOOLEAN DEFAULT FALSE AFTER status;
```

### Issue: Video Still Corrupted

**Solution 1: Check Codec**
```python
import cv2
print(cv2.getBuildInformation())
# Look for FFMPEG support
```

**Solution 2: Install VLC Player**
- Download: https://www.videolan.org/vlc/
- VLC plays almost any video format

---

## Files Modified

1. `app.py` - Email functions added/updated
2. `compiler/video_processing.py` - Codec changed to MJPG
3. `migrate_to_mysql.py` - Schema updated
4. `.env.example` - Default credentials added
5. `fix_database_and_email.sql` - SQL fix script created

---

## Quick Commands

**Restart App:**
```bash
python app.py
```

**Check Database:**
```sql
USE exam_system;
SHOW COLUMNS FROM exam_attempts;
```

**Test Email:**
```bash
python -c "from app import config; print(f'Sender: {config.SENDER_EMAIL}')"
```

---

## Expected Behavior After Fixes

1. **Admin Dashboard**: Loads submissions without errors
2. **After Exam Submission**: Admin receives email immediately
3. **After Publishing Results**: Candidate receives email
4. **Video Playback**: Opens smoothly in VLC Player
5. **Email Logs**: Check `email_logs` table in database

---

## Support

If issues persist:

1. Check app.log for errors
2. Verify MySQL is running (XAMPP)
3. Check email credentials in .env
4. Ensure camera permissions granted
5. Try VLC Player for videos

---

## Summary of Changes

### Database Changes:
- Added `is_published` column to `exam_attempts`
- Added `published_at` timestamp column
- Added `published_by` varchar column
- Added index for better performance

### Email Changes:
- Updated `send_admin_notification_email()` to actually send via SMTP
- Added new `send_candidate_result_email()` function
- Updated `publish_submission_result()` to trigger candidate email
- Added default candidate email fallback

### Video Changes:
- Prioritized MJPG codec (Windows compatible)
- Changed extension from .mp4 to .avi
- Improved error logging

---

## Status: ALL FIXES APPLIED ✅

All code changes have been made. Follow steps above to complete setup.
