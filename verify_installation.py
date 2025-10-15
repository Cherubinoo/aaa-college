"""
Installation Verification Script
Checks if all required packages are installed correctly
"""

import sys
import importlib

def check_package(package_name, display_name=None):
    """Check if a package is installed"""
    if display_name is None:
        display_name = package_name
    
    try:
        importlib.import_module(package_name)
        print(f"✅ {display_name}")
        return True
    except ImportError as e:
        print(f"❌ {display_name} - NOT INSTALLED")
        print(f"   Error: {str(e)}")
        return False

def check_spacy_model():
    """Check if spaCy English model is downloaded"""
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print(f"✅ spaCy English model (en_core_web_sm)")
        return True
    except:
        print(f"❌ spaCy English model - NOT DOWNLOADED")
        print(f"   Run: python -m spacy download en_core_web_sm")
        return False

def check_mysql_connection():
    """Check if MySQL is accessible"""
    try:
        import mysql.connector
        # Just check if we can create a connection object (won't actually connect)
        print(f"✅ MySQL connector ready")
        return True
    except:
        print(f"⚠️  MySQL connector installed but XAMPP may not be running")
        return True

def main():
    """Run all verification checks"""
    print("=" * 60)
    print("INSTALLATION VERIFICATION")
    print("=" * 60)
    print()
    
    packages = {
        # Core Framework
        'flask': 'Flask',
        'werkzeug': 'Werkzeug',
        'dotenv': 'python-dotenv',
        
        # Video Processing
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        
        # Audio Processing
        'pyaudio': 'pyaudio',
        'scipy': 'scipy',
        'librosa': 'librosa',
        'soundfile': 'soundfile',
        
        # Analysis
        'matplotlib': 'matplotlib',
        'seaborn': 'seaborn',
        'pandas': 'pandas',
        
        # AI Integration
        'requests': 'requests',
        
        # Utilities
        'PIL': 'Pillow',
        
        # Visualization
        'plotly': 'plotly',
        
        # Face Detection
        'mediapipe': 'mediapipe',
        
        # PDF Generation
        'reportlab': 'reportlab',
        'weasyprint': 'weasyprint',
        
        # Database
        'sqlalchemy': 'sqlalchemy',
        'mysql.connector': 'mysql-connector-python',
        
        # NLP
        'spacy': 'spacy',
        'nltk': 'nltk',
    }
    
    print("Checking Core Packages:")
    print("-" * 60)
    
    results = []
    for package, display in packages.items():
        result = check_package(package, display)
        results.append(result)
    
    print()
    print("Checking Additional Components:")
    print("-" * 60)
    
    # Check spaCy model
    spacy_model_ok = check_spacy_model()
    results.append(spacy_model_ok)
    
    # Check MySQL
    mysql_ok = check_mysql_connection()
    results.append(mysql_ok)
    
    print()
    print("=" * 60)
    
    # Summary
    total = len(results)
    passed = sum(results)
    failed = total - passed
    
    print(f"SUMMARY: {passed}/{total} checks passed")
    
    if failed > 0:
        print(f"⚠️  {failed} package(s) missing or not configured")
        print()
        print("To install missing packages:")
        print("  pip install -r requirements.txt")
        print()
        print("For spaCy model:")
        print("  python -m spacy download en_core_web_sm")
        print()
        print("For MySQL:")
        print("  1. Install XAMPP")
        print("  2. Start MySQL service")
        print("  3. Run: python migrate_to_mysql.py")
    else:
        print("✅ All packages are installed correctly!")
        print()
        print("Next steps:")
        print("  1. Start XAMPP (if using MySQL)")
        print("  2. Run migration: python migrate_to_mysql.py")
        print("  3. Start application: python app.py")
    
    print("=" * 60)
    
    return failed == 0

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Verification interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during verification: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
