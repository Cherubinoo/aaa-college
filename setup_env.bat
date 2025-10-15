@echo off
echo ============================================
echo Environment Configuration Setup
echo ============================================
echo.

if exist .env (
    echo ⚠️  .env file already exists!
    echo.
    set /p overwrite="Overwrite existing .env? (yes/no): "
    if /i not "%overwrite%"=="yes" (
        echo ❌ Setup cancelled.
        pause
        exit /b
    )
)

echo Creating .env file from .env.example...
copy .env.example .env

if exist .env (
    echo ✅ .env file created successfully!
    echo.
    echo 📝 Next steps:
    echo 1. Open .env file in editor
    echo 2. Update SECRET_KEY with: python -c "import secrets; print(secrets.token_hex(32))"
    echo 3. Verify MySQL settings (MYSQL_PASSWORD if needed)
    echo 4. Update email credentials if needed
    echo 5. Save the file
    echo.
    echo 🚀 Then start your application with: python app.py
) else (
    echo ❌ Failed to create .env file
)

echo.
echo ============================================
pause
