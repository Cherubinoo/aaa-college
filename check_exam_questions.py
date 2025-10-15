"""
Check if an exam has questions
"""
import mysql.connector

exam_id = 8  # Change this to check different exams

try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='exam_system'
    )
    
    cursor = conn.cursor(dictionary=True)
    
    # Get exam details
    cursor.execute("SELECT * FROM exams WHERE id = %s", (exam_id,))
    exam = cursor.fetchone()
    
    if not exam:
        print(f"❌ Exam {exam_id} not found!")
    else:
        print(f"\n{'='*60}")
        print(f"EXAM #{exam_id}: {exam['title']}")
        print(f"{'='*60}")
        print(f"Type: {exam['exam_type']}")
        print(f"Duration: {exam['duration']} minutes")
        print(f"Total Marks: {exam['total_marks']}")
        print(f"Published: {'Yes' if exam['is_published'] else 'No'}")
        print(f"{'='*60}\n")
        
        # Get questions count
        cursor.execute("SELECT COUNT(*) as count FROM questions WHERE exam_id = %s", (exam_id,))
        total_questions = cursor.fetchone()['count']
        
        print(f"Total Questions: {total_questions}")
        
        if total_questions == 0:
            print(f"\n❌ ERROR: This exam has NO QUESTIONS!")
            print(f"\nSOLUTION:")
            print(f"1. Go to: http://127.0.0.1:5000/create_exam")
            print(f"2. Create a new exam with questions")
            print(f"   OR")
            print(f"3. Edit exam {exam_id} and add questions")
        else:
            print(f"\n✅ Exam has {total_questions} question(s)")
            
            # Show question types
            cursor.execute("""
                SELECT question_type, COUNT(*) as count 
                FROM questions 
                WHERE exam_id = %s 
                GROUP BY question_type
            """, (exam_id,))
            
            question_types = cursor.fetchall()
            print(f"\nQuestion Breakdown:")
            for qt in question_types:
                allocated_marker = ""
                if exam['exam_type'] == 'programming':
                    cursor.execute("""
                        SELECT COUNT(*) as count 
                        FROM questions 
                        WHERE exam_id = %s AND question_type = %s AND is_allocated = 1
                    """, (exam_id, qt['question_type']))
                    allocated = cursor.fetchone()['count']
                    allocated_marker = f" ({allocated} allocated)" if qt['question_type'] == 'programming' else ""
                
                print(f"  - {qt['question_type']}: {qt['count']}{allocated_marker}")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Error: {e}")
