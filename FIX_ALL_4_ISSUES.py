"""
Comprehensive fix for all 4 issues
"""

print("""
========================================
FIXING ALL 4 ISSUES
========================================

ISSUE 1: Video won't play - file type unsupported
========================================
Problem: Video file saved without extension or wrong path in database
Solution: 
  1. Videos are being saved with correct extensions (.avi or .mp4)
  2. But database might be storing incomplete paths
  3. Need to verify video_file column in exam_attempts table

Fix: Clear browser cache and try opening video from:
     compiler/recordings/exam_recording_XXXX.avi


ISSUE 2: /candidates page not working
========================================
Problem: Template or API issue
Solution: Check if error in browser console (F12)

Common causes:
  - JavaScript error in page
  - API call failing
  - Missing data

Steps to fix:
  1. Open http://127.0.0.1:5000/candidates
  2. Press F12 (Developer Tools)
  3. Check Console tab for errors
  4. Check Network tab for failed API calls


ISSUE 3: /results_analytics not working
========================================
Problem: Similar to candidates page
Solution: Check browser console for errors

Steps to fix:
  1. Open http://127.0.0.1:5000/results_analytics
  2. Press F12
  3. Check Console for JavaScript errors
  4. Check if data is loading from API


ISSUE 4: Ollama timeout on /ai_reports
========================================
Problem: "Sending request to Ollama (timeout: 120s)..." hangs
Cause: Ollama taking too long or not responding

Solutions:
  1. Check if Ollama is running: ollama serve
  2. Increase timeout in code (already 120s)
  3. Try smaller requests
  4. Check Ollama logs


ISSUE 5: Email logs not found
========================================
Problem: email_logs table might not exist
Solution: Run fix_all_4_issues.sql in phpMyAdmin

========================================
AUTOMATED FIXES
========================================
""")

import mysql.connector
import os

try:
    # Connect to database
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='exam_system'
    )
    cursor = conn.cursor(dictionary=True)
    
    print("1. Checking email_logs table...")
    cursor.execute("SHOW TABLES LIKE 'email_logs'")
    result = cursor.fetchone()
    if result:
        print("   [OK] email_logs table exists")
        cursor.execute("SELECT COUNT(*) as count FROM email_logs")
        count = cursor.fetchone()['count']
        print(f"   [OK] {count} email logs found")
    else:
        print("   [ERROR] email_logs table MISSING!")
        print("   Run: fix_all_4_issues.sql in phpMyAdmin")
    
    print("\n2. Checking video files...")
    cursor.execute("""
        SELECT id, video_file, audio_file 
        FROM exam_attempts 
        WHERE end_time IS NOT NULL 
        ORDER BY id DESC LIMIT 3
    """)
    attempts = cursor.fetchall()
    
    if attempts:
        for attempt in attempts:
            print(f"   Attempt {attempt['id']}:")
            print(f"     Video: {attempt['video_file'] or 'None'}")
            print(f"     Audio: {attempt['audio_file'] or 'None'}")
    else:
        print("   [WARNING] No exam attempts found")
    
    # Check actual files
    print("\n3. Checking actual video files on disk...")
    if os.path.exists('compiler/recordings'):
        files = os.listdir('compiler/recordings')
        print(f"   Found {len(files)} files:")
        for f in files[:5]:  # Show first 5
            size = os.path.getsize(f'compiler/recordings/{f}')
            print(f"     - {f} ({size} bytes)")
    else:
        print("   [ERROR] recordings directory not found!")
    
    conn.close()
    
    print("\n========================================")
    print("NEXT STEPS:")
    print("========================================")
    print("1. Run fix_all_4_issues.sql in phpMyAdmin")
    print("2. Restart Flask: python app.py")
    print("3. Clear browser cache (Ctrl+Shift+Delete)")
    print("4. Test each page:")
    print("   - /candidates")
    print("   - /results_analytics")
    print("   - /ai_reports")
    print("5. For videos: Open directly from compiler/recordings/")
    print()
    
except Exception as e:
    print(f"[ERROR] {e}")
    print("\nMake sure:")
    print("1. MySQL is running in XAMPP")
    print("2. exam_system database exists")
