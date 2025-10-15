@echo off
echo ========================================
echo MySQL + NLP Setup Script
echo ========================================
echo.

echo [1/5] Installing MySQL Connector...
pip install mysql-connector-python
echo.

echo [2/5] Installing NLP Libraries...
pip install spacy nltk
echo.

echo [3/5] Downloading spaCy English Model...
python -m spacy download en_core_web_sm
echo.

echo [4/5] Downloading NLTK Data...
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('averaged_perceptron_tagger')"
echo.

echo [5/5] Testing Installations...
python -c "import mysql.connector; print('✅ MySQL Connector installed')"
python -c "import spacy; print('✅ spaCy installed')"
python -c "import nltk; print('✅ NLTK installed')"
echo.

echo ========================================
echo ✅ Setup Complete!
echo ========================================
echo.
echo Next Steps:
echo 1. Start XAMPP (Apache + MySQL)
echo 2. Run: python migrate_to_mysql.py
echo 3. Start app: python app.py
echo.
pause
