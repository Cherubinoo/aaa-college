import mysql.connector
import sys

try:
    # Test MySQL connection
    print("Testing MySQL connection...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='exam_system'
    )
    cursor = conn.cursor()
    print("[OK] MySQL connection successful!")
    
    # Check exam_attempts table
    print("\n--- Checking exam_attempts table ---")
    cursor.execute("SELECT COUNT(*) FROM exam_attempts")
    total = cursor.fetchone()[0]
    print(f"Total exam attempts: {total}")
    
    cursor.execute("SELECT COUNT(*) FROM exam_attempts WHERE status = 'completed'")
    completed = cursor.fetchone()[0]
    print(f"Completed attempts: {completed}")
    
    # Check if is_published column exists
    cursor.execute("SHOW COLUMNS FROM exam_attempts LIKE 'is_published'")
    cols = cursor.fetchall()
    if cols:
        print("[OK] is_published column exists")
    else:
        print("[ERROR] is_published column MISSING")
        print("Run this SQL: ALTER TABLE exam_attempts ADD COLUMN is_published BOOLEAN DEFAULT FALSE;")
    
    # Check sample data
    if completed > 0:
        print("\n--- Sample completed exams ---")
        cursor.execute("""
            SELECT ea.id, ea.candidate_username, ea.status, ea.score, e.title
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.status = 'completed'
            LIMIT 5
        """)
        for row in cursor.fetchall():
            print(f"ID: {row[0]}, User: {row[1]}, Status: {row[2]}, Score: {row[3]}, Exam: {row[4]}")
    else:
        print("\n[WARNING] No completed exams found!")
        print("Need to take and submit at least one exam for submissions to show.")
    
    # Check exams table
    print("\n--- Checking exams table ---")
    cursor.execute("SELECT COUNT(*) FROM exams")
    total_exams = cursor.fetchone()[0]
    print(f"Total exams: {total_exams}")
    
    # Check candidates table
    print("\n--- Checking candidates table ---")
    cursor.execute("SELECT COUNT(*) FROM candidates")
    total_candidates = cursor.fetchone()[0]
    print(f"Total candidates: {total_candidates}")
    
    conn.close()
    print("\n[OK] Database check complete!")
    
except mysql.connector.Error as e:
    print(f"[ERROR] MySQL Error: {e}")
    print("Make sure XAMPP MySQL is running!")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Error: {e}")
    sys.exit(1)
