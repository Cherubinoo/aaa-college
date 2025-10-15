"""
Project Cleanup Script
Identifies and removes unwanted/duplicate files
"""

import os
from pathlib import Path
import shutil
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Project root directory
PROJECT_ROOT = Path(__file__).parent

# Files to DELETE (unwanted/duplicate)
FILES_TO_DELETE = [
    # Duplicate requirements file
    'requirements_mysql_nlp.txt',  # Use main requirements.txt instead
    
    # Old database file (now using MySQL)
    'compiler/exam_database.db',
    'compiler/exam_system.db',
    'exam_system.db',
    '*.db',  # All SQLite databases
    
    # Duplicate documentation (keep only essential ones)
    'IMPORT_FIXES_APPLIED.md',  # Technical note, not needed
    'AUTO_SAVE_RECORDINGS.md',  # Feature-specific, can be in main docs
    'CANDIDATE_LOGIN_FIX.md',  # Technical fix, not needed
    'REQUIREMENTS_EXPLANATION.md',  # Redundant with INSTALLATION_GUIDE.md
    
    # Duplicate quick start (keep only one)
    'QUICK_START_GUIDE.md',  # Keep QUICK_START.md instead
    
    # Temporary/test files
    '*.pyc',
    '__pycache__',
    '*.pyo',
    '*.pyd',
    '.pytest_cache',
    '.coverage',
    'htmlcov',
    
    # IDE files
    '.vscode',
    '.idea',
    '*.swp',
    '*.swo',
    '*~',
    
    # OS files
    '.DS_Store',
    'Thumbs.db',
    'desktop.ini',
]

# Files to KEEP (important)
ESSENTIAL_FILES = [
    'app.py',
    'requirements.txt',
    'README.md',
    'mysql_config.py',
    'migrate_to_mysql.py',
    'nlp_chatbot.py',
    'test_mysql_connection.py',
    'verify_installation.py',
    'setup_mysql_nlp.bat',
    'setup_system.py',
    '.gitignore',
    '.env.example',
    
    # Essential documentation
    'INSTALLATION_GUIDE.md',
    'MYSQL_NLP_MIGRATION_GUIDE.md',
    'MYSQL_NLP_IMPLEMENTATION_SUMMARY.md',
    'ADMIN_DASHBOARD_ENHANCEMENTS.md',
    'CANDIDATE_SYSTEM_CHANGES.md',
    'GOOGLE_FACE_MESH_INTEGRATION.md',
    'IMPLEMENTATION_SUMMARY.md',
    'OLLAMA_TROUBLESHOOTING.md',
    'QUICK_START.md',
    
    # Face landmarks model
    'shape_predictor_68_face_landmarks.dat',
]

def scan_for_unwanted_files():
    """Scan project for unwanted files"""
    unwanted = []
    
    for root, dirs, files in os.walk(PROJECT_ROOT):
        # Skip certain directories
        if any(skip in root for skip in ['.git', 'node_modules', 'venv', 'env']):
            continue
        
        for file in files:
            file_path = Path(root) / file
            rel_path = file_path.relative_to(PROJECT_ROOT)
            
            # Check if file matches deletion patterns
            for pattern in FILES_TO_DELETE:
                if pattern.startswith('*'):
                    # Wildcard pattern
                    if file.endswith(pattern[1:]):
                        if str(rel_path) not in ESSENTIAL_FILES:
                            unwanted.append(file_path)
                        break
                else:
                    # Exact match or path match
                    if str(rel_path) == pattern or file == pattern:
                        unwanted.append(file_path)
                        break
    
    return unwanted

def remove_files(files_list, dry_run=True):
    """Remove files (dry_run by default for safety)"""
    if not files_list:
        logger.info("✅ No unwanted files found!")
        return
    
    logger.info(f"\n📋 Found {len(files_list)} unwanted file(s):")
    logger.info("=" * 60)
    
    for file_path in files_list:
        rel_path = file_path.relative_to(PROJECT_ROOT)
        size = file_path.stat().st_size if file_path.exists() else 0
        size_kb = size / 1024
        
        logger.info(f"  • {rel_path} ({size_kb:.2f} KB)")
    
    logger.info("=" * 60)
    
    if dry_run:
        logger.info("\n⚠️  DRY RUN MODE - No files deleted")
        logger.info("To actually delete files, run: python cleanup_project.py --delete")
        return
    
    # Actually delete files
    logger.info("\n🗑️  Deleting files...")
    deleted_count = 0
    total_size = 0
    
    for file_path in files_list:
        try:
            size = file_path.stat().st_size
            if file_path.is_file():
                file_path.unlink()
            elif file_path.is_dir():
                shutil.rmtree(file_path)
            
            deleted_count += 1
            total_size += size
            logger.info(f"  ✅ Deleted: {file_path.relative_to(PROJECT_ROOT)}")
        except Exception as e:
            logger.error(f"  ❌ Failed to delete {file_path}: {e}")
    
    logger.info(f"\n✅ Deleted {deleted_count} file(s)")
    logger.info(f"💾 Freed up {total_size / 1024 / 1024:.2f} MB")

def consolidate_documentation():
    """Suggest consolidating duplicate documentation"""
    docs_to_consolidate = [
        ('QUICK_START.md', 'Keep this - best for quick setup'),
        ('QUICK_START_GUIDE.md', 'Delete this - duplicate'),
        ('INSTALLATION_GUIDE.md', 'Keep this - comprehensive guide'),
        ('REQUIREMENTS_EXPLANATION.md', 'Delete this - covered in INSTALLATION_GUIDE'),
    ]
    
    logger.info("\n📚 Documentation Consolidation Suggestions:")
    logger.info("=" * 60)
    for doc, action in docs_to_consolidate:
        logger.info(f"  • {doc}")
        logger.info(f"    → {action}")
    logger.info("=" * 60)

def main():
    """Main cleanup function"""
    import sys
    
    print("=" * 60)
    print("PROJECT CLEANUP SCRIPT")
    print("=" * 60)
    print()
    
    # Check if delete mode
    delete_mode = '--delete' in sys.argv or '-d' in sys.argv
    
    if not delete_mode:
        print("⚠️  Running in DRY RUN mode (safe preview)")
        print("No files will be deleted. This is just a preview.")
        print()
    else:
        print("🗑️  DELETION MODE ACTIVATED")
        print("Files WILL be permanently deleted!")
        print()
        response = input("Are you sure you want to continue? (yes/no): ")
        if response.lower() != 'yes':
            print("❌ Cleanup cancelled.")
            return
        print()
    
    # Scan for unwanted files
    logger.info("🔍 Scanning for unwanted files...")
    unwanted_files = scan_for_unwanted_files()
    
    # Remove files
    remove_files(unwanted_files, dry_run=not delete_mode)
    
    # Show documentation suggestions
    print()
    consolidate_documentation()
    
    # Summary
    print()
    print("=" * 60)
    print("CLEANUP SUMMARY")
    print("=" * 60)
    print(f"  Files scanned: {len(list(PROJECT_ROOT.rglob('*')))}")
    print(f"  Unwanted files found: {len(unwanted_files)}")
    print(f"  Files deleted: {len(unwanted_files) if delete_mode else 0}")
    print()
    
    if not delete_mode:
        print("💡 To delete files, run:")
        print("   python cleanup_project.py --delete")
    else:
        print("✅ Cleanup complete!")
    
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Cleanup interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during cleanup: {e}")
        import traceback
        traceback.print_exc()
