"""
Add is_allocated column to exam_questions table
Run this once to enable programming problem allocation feature
"""

import mysql.connector
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_is_allocated_column():
    """Add is_allocated column to exam_questions table"""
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
            AND TABLE_NAME = 'questions' 
            AND COLUMN_NAME = 'is_allocated'
        """)
        
        exists = cursor.fetchone()[0]
        
        if exists:
            logger.info("✅ Column 'is_allocated' already exists in questions table")
        else:
            # Add the column
            logger.info("Adding 'is_allocated' column to questions table...")
            cursor.execute("""
                ALTER TABLE questions 
                ADD COLUMN is_allocated TINYINT(1) DEFAULT 0
                COMMENT 'Whether this question is allocated/active for the exam'
            """)
            conn.commit()
            logger.info("✅ Successfully added 'is_allocated' column to questions table")
        
        # Set all existing programming questions to allocated by default
        cursor.execute("""
            UPDATE questions 
            SET is_allocated = 1 
            WHERE question_type = 'programming' AND is_allocated IS NULL
        """)
        
        updated = cursor.rowcount
        if updated > 0:
            conn.commit()
            logger.info(f"✅ Set {updated} existing programming questions as allocated")
        
        cursor.close()
        conn.close()
        
        logger.info("=" * 60)
        logger.info("DATABASE UPDATE COMPLETE!")
        logger.info("=" * 60)
        logger.info("You can now use the Programming Problem Allocation feature!")
        logger.info("Go to: Admin → Manage Exams → Click 'Problems' button")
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
    logger.info("DATABASE MIGRATION: Add is_allocated Column")
    logger.info("=" * 60)
    
    success = add_is_allocated_column()
    
    if success:
        print("\n✅ Migration completed successfully!")
        print("Restart your Flask application: python app.py")
    else:
        print("\n❌ Migration failed! Check the error messages above.")
