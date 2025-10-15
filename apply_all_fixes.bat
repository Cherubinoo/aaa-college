@echo off
echo ========================================
echo   FIXING ALL 5 ISSUES
echo ========================================
echo.

echo Issue 1-3: Database fixes
echo Issue 4: Video format fix
echo Issue 5: MediaPipe face mesh overlay
echo.

pause
echo.

echo Step 1: Backing up old video processor...
cd compiler
if exist video_processing.py (
    copy video_processing.py video_processing_backup.py
    echo ✓ Backup created: video_processing_backup.py
) else (
    echo ✗ video_processing.py not found!
)
echo.

echo Step 2: Replacing with new video processor...
if exist video_processing_new.py (
    del video_processing.py
    ren video_processing_new.py video_processing.py
    echo ✓ New video processor installed
    echo ✓ Now includes MediaPipe face mesh overlay
    echo ✓ MP4 format for better compatibility
) else (
    echo ✗ video_processing_new.py not found!
    echo   Please create it first from the documentation
)
cd ..
echo.

echo ========================================
echo   NEXT STEPS:
echo ========================================
echo.
echo 1. Run fix_all_5_issues.sql in phpMyAdmin
echo    - Open http://localhost/phpmyadmin
echo    - Select exam_system database
echo    - Go to SQL tab
echo    - Copy/paste the SQL script
echo    - Click Go
echo.
echo 2. Restart Flask application:
echo    - Press Ctrl+C in terminal
echo    - Run: python app.py
echo.
echo 3. Test everything:
echo    - Admin submissions: http://127.0.0.1:5000/admin/submissions
echo    - Manage candidates: http://127.0.0.1:5000/candidates
echo    - Take a test exam with camera
echo    - Check video in compiler/recordings/
echo.
echo ========================================
echo   READ SOLVE_ALL_5_ISSUES.md for details
echo ========================================
echo.
pause
