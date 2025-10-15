@echo off
REM Set UTF-8 encoding for Windows console
chcp 65001 > nul

REM Set Python to use UTF-8 encoding
set PYTHONIOENCODING=utf-8

echo ========================================
echo Starting Exam System Application
echo ========================================
echo.

python app.py

pause
