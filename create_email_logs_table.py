"""
Create email_logs table if it doesn't exist
Run this to fix email logs functionality
"""

import mysql.connector
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_email_logs_table():
    """Create email_logs table"""
    try:
        # Connect to database
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='exam_system'
        )
        
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = 'exam_system' 
            AND TABLE_NAME = 'email_logs'
        """)
        
        exists = cursor.fetchone()[0]
        
        if exists:
            logger.info("✅ Table 'email_logs' already exists")
            
            # Check if there are any logs
            cursor.execute("SELECT COUNT(*) FROM email_logs")
            count = cursor.fetchone()[0]
            logger.info(f"📧 Found {count} email log(s) in database")
            
        else:
            # Create the table
            logger.info("Creating 'email_logs' table...")
            cursor.execute("""
                CREATE TABLE email_logs (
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
            """)
            conn.commit()
            logger.info("✅ Successfully created 'email_logs' table")
        
        cursor.close()
        conn.close()
        
        logger.info("=" * 60)
        logger.info("DATABASE SETUP COMPLETE!")
        logger.info("=" * 60)
        logger.info("Email logs functionality is now ready!")
        logger.info("=" * 60)
        
        return True
        
    except mysql.connector.Error as e:
        logger.error(f"❌ Database error: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("EMAIL LOGS TABLE SETUP")
    logger.info("=" * 60)
    
    success = create_email_logs_table()
    
    if success:
        print("\n✅ Setup completed successfully!")
        print("Email logs should now work in the admin dashboard.")
        print("\nNOTE: Logs will only show up after emails are sent.")
        print("To test:")
        print("1. Complete an exam as a candidate")
        print("2. Admin will receive notification email")
        print("3. Email will be logged in database")
        print("4. Check 'Email Logs' in admin dashboard")
    else:
        print("\n❌ Setup failed! Check the error messages above.")
