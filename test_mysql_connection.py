"""
Test MySQL Connection and Create Tables
Run this to verify MySQL connection and create all tables
"""

import mysql.connector
from mysql.connector import Error
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',  # Change if you set a password
    'charset': 'utf8mb4'
}

DATABASE_NAME = 'exam_system'

def test_connection():
    """Test MySQL connection"""
    try:
        conn = mysql.connector.connect(**MYSQL_CONFIG)
        if conn.is_connected():
            logger.info("✅ MySQL connection successful!")
            cursor = conn.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            logger.info(f"✅ MySQL version: {version[0]}")
            cursor.close()
            conn.close()
            return True
    except Error as e:
        logger.error(f"❌ Error connecting to MySQL: {e}")
        logger.error("\nMake sure:")
        logger.error("1. XAMPP is running")
        logger.error("2. MySQL service is started (green in XAMPP)")
        logger.error("3. Port 3306 is not blocked")
        return False

def create_database():
    """Create database if not exists"""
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

def create_tables():
    """Create all tables"""
    try:
        conn = mysql.connector.connect(
            **MYSQL_CONFIG,
            database=DATABASE_NAME
        )
        cursor = conn.cursor()
        
        tables_created = 0
        
        # 1. Candidates table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: candidates")
        
        # 2. Exams table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: exams")
        
        # 3. Questions table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: questions")
        
        # 4. Exam allocations table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: exam_allocations")
        
        # 5. Exam attempts table
        cursor.execute('''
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
                video_file VARCHAR(500),
                audio_file VARCHAR(500),
                cheating_log JSON,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
                INDEX idx_candidate (candidate_username),
                INDEX idx_session (session_id),
                INDEX idx_status (status)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        tables_created += 1
        logger.info("✅ Created table: exam_attempts")
        
        # 6. Exam answers table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: exam_answers")
        
        # 7. Email logs table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: email_logs")
        
        # 8. Chatbot sessions table
        cursor.execute('''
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
        ''')
        tables_created += 1
        logger.info("✅ Created table: chatbot_sessions")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"\n✅ Successfully created {tables_created} tables!")
        return True
        
    except Error as e:
        logger.error(f"❌ Error creating tables: {e}")
        return False

def verify_tables():
    """Verify all tables exist"""
    try:
        conn = mysql.connector.connect(
            **MYSQL_CONFIG,
            database=DATABASE_NAME
        )
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        logger.info(f"\n📊 Tables in database '{DATABASE_NAME}':")
        for i, table in enumerate(tables, 1):
            logger.info(f"  {i}. {table[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        logger.error(f"❌ Error verifying tables: {e}")
        return False

def main():
    """Main function"""
    print("=" * 60)
    print("MySQL CONNECTION TEST AND TABLE CREATION")
    print("=" * 60)
    print()
    
    # Step 1: Test connection
    print("Step 1: Testing MySQL connection...")
    if not test_connection():
        print("\n❌ Cannot connect to MySQL. Please start XAMPP MySQL service.")
        return False
    print()
    
    # Step 2: Create database
    print("Step 2: Creating database...")
    if not create_database():
        print("\n❌ Failed to create database.")
        return False
    print()
    
    # Step 3: Create tables
    print("Step 3: Creating tables...")
    if not create_tables():
        print("\n❌ Failed to create tables.")
        return False
    print()
    
    # Step 4: Verify tables
    print("Step 4: Verifying tables...")
    if not verify_tables():
        print("\n❌ Failed to verify tables.")
        return False
    print()
    
    print("=" * 60)
    print("✅ SETUP COMPLETE!")
    print("=" * 60)
    print("\n📌 Next steps:")
    print("1. Open phpMyAdmin: http://localhost/phpmyadmin")
    print("2. Check 'exam_system' database")
    print("3. Verify 8 tables are created")
    print("4. Run application: python app.py")
    print()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ Setup failed. Check errors above.")
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
