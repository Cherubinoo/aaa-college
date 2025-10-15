"""
Database Migration Script: SQLite to MySQL (XAMPP)
This script migrates all data from SQLite to MySQL database
"""

import sqlite3
import mysql.connector
from mysql.connector import Error
import json
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',  # Change if you set a password in XAMPP
    'charset': 'utf8mb4'
}

DATABASE_NAME = 'exam_system'
SQLITE_DB_PATH = 'compiler/exam_database.db'

def create_mysql_database():
    """Create MySQL database if it doesn't exist"""
    try:
        conn = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        logger.info(f"✅ Database '{DATABASE_NAME}' created/verified")
        cursor.close()
        conn.close()
        return True
    except Error as e:
        logger.error(f"❌ Error creating database: {e}")
        return False

def get_mysql_connection():
    """Get MySQL connection to exam_system database"""
    try:
        conn = mysql.connector.connect(
            **MYSQL_CONFIG,
            database=DATABASE_NAME
        )
        return conn
    except Error as e:
        logger.error(f"❌ Error connecting to MySQL: {e}")
        return None

def create_mysql_tables(mysql_conn):
    """Create all tables in MySQL"""
    cursor = mysql_conn.cursor()
    
    tables = {
        'candidates': '''
            CREATE TABLE IF NOT EXISTS candidates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                phone VARCHAR(50),
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_username (username),
                INDEX idx_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'exams': '''
            CREATE TABLE IF NOT EXISTS exams (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                exam_type VARCHAR(50) NOT NULL,
                duration INT NOT NULL,
                total_marks INT NOT NULL,
                created_by VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                is_published BOOLEAN DEFAULT FALSE,
                published_at TIMESTAMP NULL,
                INDEX idx_exam_type (exam_type),
                INDEX idx_created_by (created_by)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'questions': '''
            CREATE TABLE IF NOT EXISTS questions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                exam_id INT NOT NULL,
                question_type VARCHAR(50) NOT NULL,
                question_text TEXT NOT NULL,
                options JSON,
                correct_answer TEXT,
                explanation TEXT,
                marks INT NOT NULL,
                difficulty VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
                INDEX idx_exam_id (exam_id),
                INDEX idx_question_type (question_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'exam_allocations': '''
            CREATE TABLE IF NOT EXISTS exam_allocations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                exam_id INT NOT NULL,
                candidate_username VARCHAR(255) NOT NULL,
                allocated_by VARCHAR(255) NOT NULL,
                allocated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
                UNIQUE KEY unique_allocation (exam_id, candidate_username),
                INDEX idx_candidate (candidate_username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'exam_attempts': '''
            CREATE TABLE IF NOT EXISTS exam_attempts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                exam_id INT NOT NULL,
                candidate_username VARCHAR(255) NOT NULL,
                candidate_name VARCHAR(255),
                candidate_email VARCHAR(255),
                session_id VARCHAR(255) UNIQUE NOT NULL,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP NULL,
                score DECIMAL(10,2) DEFAULT 0,
                total_marks INT DEFAULT 0,
                percentage DECIMAL(5,2) DEFAULT 0,
                status VARCHAR(50) DEFAULT 'in_progress',
                is_published BOOLEAN DEFAULT FALSE,
                published_at TIMESTAMP NULL,
                published_by VARCHAR(255),
                video_file VARCHAR(500),
                audio_file VARCHAR(500),
                cheating_log JSON,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
                INDEX idx_candidate (candidate_username),
                INDEX idx_session (session_id),
                INDEX idx_status (status),
                INDEX idx_is_published (is_published)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'exam_answers': '''
            CREATE TABLE IF NOT EXISTS exam_answers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                attempt_id INT NOT NULL,
                question_id INT NOT NULL,
                answer_text TEXT,
                is_correct BOOLEAN DEFAULT FALSE,
                marks_obtained DECIMAL(10,2) DEFAULT 0,
                time_taken INT DEFAULT 0,
                answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (attempt_id) REFERENCES exam_attempts(id) ON DELETE CASCADE,
                FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
                INDEX idx_attempt (attempt_id),
                INDEX idx_question (question_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'email_logs': '''
            CREATE TABLE IF NOT EXISTS email_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                recipient_email VARCHAR(255) NOT NULL,
                subject VARCHAR(500),
                body TEXT,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                exam_id INT,
                attempt_id INT,
                status VARCHAR(50) DEFAULT 'sent',
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE SET NULL,
                FOREIGN KEY (attempt_id) REFERENCES exam_attempts(id) ON DELETE SET NULL,
                INDEX idx_recipient (recipient_email),
                INDEX idx_exam (exam_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''',
        
        'chatbot_sessions': '''
            CREATE TABLE IF NOT EXISTS chatbot_sessions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL,
                user_type VARCHAR(50) NOT NULL,
                username VARCHAR(255) NOT NULL,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                context_data JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_session (session_id),
                INDEX idx_username (username),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        '''
    }
    
    try:
        for table_name, create_sql in tables.items():
            cursor.execute(create_sql)
            logger.info(f"✅ Created table: {table_name}")
        mysql_conn.commit()
        return True
    except Error as e:
        logger.error(f"❌ Error creating tables: {e}")
        return False
    finally:
        cursor.close()

def migrate_table_data(sqlite_conn, mysql_conn, table_name, column_mapping=None):
    """Migrate data from SQLite table to MySQL table"""
    try:
        # Get data from SQLite
        sqlite_cursor = sqlite_conn.cursor()
        sqlite_cursor.execute(f"SELECT * FROM {table_name}")
        rows = sqlite_cursor.fetchall()
        
        if not rows:
            logger.info(f"⚠️  No data to migrate for table: {table_name}")
            return True
        
        # Get column names
        column_names = [description[0] for description in sqlite_cursor.description]
        
        # Prepare MySQL insert
        mysql_cursor = mysql_conn.cursor()
        placeholders = ', '.join(['%s'] * len(column_names))
        columns = ', '.join(column_names)
        insert_sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        # Convert data and insert
        migrated_count = 0
        for row in rows:
            try:
                # Convert row data (handle JSON fields, booleans, etc.)
                converted_row = []
                for i, value in enumerate(row):
                    col_name = column_names[i]
                    
                    # Handle JSON fields
                    if col_name in ['options', 'cheating_log', 'context_data']:
                        if value and isinstance(value, str):
                            try:
                                # Validate JSON
                                json.loads(value)
                                converted_row.append(value)
                            except:
                                converted_row.append(None)
                        else:
                            converted_row.append(value)
                    # Handle boolean fields
                    elif col_name in ['is_active', 'is_published', 'is_correct']:
                        converted_row.append(bool(value) if value is not None else False)
                    else:
                        converted_row.append(value)
                
                mysql_cursor.execute(insert_sql, converted_row)
                migrated_count += 1
            except Error as e:
                logger.warning(f"⚠️  Skipped row in {table_name}: {e}")
                continue
        
        mysql_conn.commit()
        logger.info(f"✅ Migrated {migrated_count} rows from {table_name}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error migrating {table_name}: {e}")
        return False
    finally:
        if 'sqlite_cursor' in locals():
            sqlite_cursor.close()
        if 'mysql_cursor' in locals():
            mysql_cursor.close()

def main():
    """Main migration function"""
    print("=" * 60)
    print("DATABASE MIGRATION: SQLite → MySQL (XAMPP)")
    print("=" * 60)
    print()
    
    # Check if SQLite database exists
    if not Path(SQLITE_DB_PATH).exists():
        logger.error(f"❌ SQLite database not found at: {SQLITE_DB_PATH}")
        return False
    
    # Step 1: Create MySQL database
    print("📦 Step 1: Creating MySQL database...")
    if not create_mysql_database():
        return False
    print()
    
    # Step 2: Connect to databases
    print("🔌 Step 2: Connecting to databases...")
    sqlite_conn = sqlite3.connect(SQLITE_DB_PATH)
    mysql_conn = get_mysql_connection()
    
    if not mysql_conn:
        sqlite_conn.close()
        return False
    
    logger.info("✅ Connected to both databases")
    print()
    
    # Step 3: Create MySQL tables
    print("🏗️  Step 3: Creating MySQL tables...")
    if not create_mysql_tables(mysql_conn):
        sqlite_conn.close()
        mysql_conn.close()
        return False
    print()
    
    # Step 4: Migrate data
    print("📊 Step 4: Migrating data...")
    tables_to_migrate = [
        'candidates',
        'exams',
        'questions',
        'exam_allocations',
        'exam_attempts',
        'exam_answers',
        'email_logs',
        'chatbot_sessions'
    ]
    
    for table in tables_to_migrate:
        # Check if table exists in SQLite
        cursor = sqlite_conn.cursor()
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
        if cursor.fetchone():
            migrate_table_data(sqlite_conn, mysql_conn, table)
        else:
            logger.warning(f"⚠️  Table {table} not found in SQLite, skipping...")
        cursor.close()
    
    print()
    
    # Close connections
    sqlite_conn.close()
    mysql_conn.close()
    
    print("=" * 60)
    print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print()
    print("📌 Next Steps:")
    print("1. Verify data in phpMyAdmin (http://localhost/phpmyadmin)")
    print("2. Update application to use MySQL configuration")
    print("3. Test the application thoroughly")
    print()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ Migration failed. Please check the errors above.")
    except KeyboardInterrupt:
        print("\n\n⚠️  Migration interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
