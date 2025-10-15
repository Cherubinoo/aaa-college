@echo off
echo ========================================
echo   APPLYING ALL FIXES
echo ========================================
echo.

echo Step 1: Checking if .env file exists...
if exist .env (
    echo .env file found
) else (
    echo Creating .env from .env.example...
    copy .env.example .env
    echo .env file created
)

echo.
echo Step 2: Updating .env with correct credentials...
echo SENDER_EMAIL=delightcherubino@gmail.com > .env.temp
echo SENDER_PASSWORD=lorgpavncabzprby >> .env.temp
echo ADMIN_EMAIL=953623243023@ritrjpm.ac.in >> .env.temp
echo DEFAULT_CANDIDATE_EMAIL=953623243097@ritrjpm.ac.in >> .env.temp
echo EMAIL_ENABLE=True >> .env.temp
echo SMTP_SERVER=smtp.gmail.com >> .env.temp
echo SMTP_PORT=587 >> .env.temp
echo SMTP_USE_TLS=True >> .env.temp
echo SENDER_NAME=Exam System >> .env.temp

REM Append other settings from .env.example
echo.
echo DEBUG=True >> .env.temp
echo FLASK_ENV=development >> .env.temp
echo SECRET_KEY=your_secret_key_change_in_production >> .env.temp
echo HOST=0.0.0.0 >> .env.temp
echo PORT=5000 >> .env.temp
echo.
echo MYSQL_HOST=localhost >> .env.temp
echo MYSQL_PORT=3306 >> .env.temp
echo MYSQL_USER=root >> .env.temp
echo MYSQL_PASSWORD= >> .env.temp
echo MYSQL_DATABASE=exam_system >> .env.temp
echo.
echo OLLAMA_ENABLE=True >> .env.temp
echo FACE_DETECTION_ENABLE=True >> .env.temp
echo AUDIO_MONITORING_ENABLE=True >> .env.temp

move /Y .env.temp .env
echo .env file updated with correct credentials

echo.
echo ========================================
echo   NEXT STEPS:
echo ========================================
echo 1. Run fix_database_and_email.sql in phpMyAdmin
echo 2. Restart Flask app: python app.py
echo 3. Test at: http://127.0.0.1:5000
echo.
echo Read FIX_ALL_ISSUES.md for detailed instructions
echo.
pause
