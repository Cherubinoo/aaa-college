"""
Add violation_log column to exam_attempts table
Run this once to enable violation logging feature
"""

import mysql.connector
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_violation_log_column():
    """Add violation_log column to exam_attempts table"""
    try:
        # Connect to database
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='exam_system'
        )
        
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = 'exam_system' 
            AND TABLE_NAME = 'exam_attempts' 
            AND COLUMN_NAME = 'violation_log'
        """)
        
        exists = cursor.fetchone()[0]
        
        if exists:
            logger.info("✅ Column 'violation_log' already exists in exam_attempts table")
        else:
            # Add the column
            logger.info("Adding 'violation_log' column to exam_attempts table...")
            cursor.execute("""
                ALTER TABLE exam_attempts 
                ADD COLUMN violation_log TEXT
                COMMENT 'JSON log of AI-detected violations during exam'
            """)
            conn.commit()
            logger.info("✅ Successfully added 'violation_log' column to exam_attempts table")
        
        cursor.close()
        conn.close()
        
        logger.info("=" * 60)
        logger.info("DATABASE UPDATE COMPLETE!")
        logger.info("=" * 60)
        logger.info("Violation logs will now be saved and sent in emails!")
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
    logger.info("DATABASE MIGRATION: Add violation_log Column")
    logger.info("=" * 60)
    
    success = add_violation_log_column()
    
    if success:
        print("\n✅ Migration completed successfully!")
        print("Restart your Flask application: python app.py")
    else:
        print("\n❌ Migration failed! Check the error messages above.")
