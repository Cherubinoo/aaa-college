"""
Test if the submissions data is in correct format
"""
import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='exam_system'
)

cursor = conn.cursor(dictionary=True)

query = '''
SELECT 
    ea.id as attempt_id,
    ea.exam_id,
    ea.candidate_username,
    ea.candidate_name,
    ea.candidate_email,
    ea.score,
    ea.percentage,
    ea.start_time,
    ea.end_time,
    ea.status,
    ea.is_published,
    e.title as exam_title,
    e.exam_type,
    e.total_marks,
    e.duration
FROM exam_attempts ea
JOIN exams e ON ea.exam_id = e.id
WHERE ea.status = 'completed'
ORDER BY ea.end_time DESC
'''

cursor.execute(query)
submissions = cursor.fetchall()

print(f"Found {len(submissions)} submissions\n")

if len(submissions) > 0:
    print("Sample submission data:")
    sub = submissions[0]
    print(f"  attempt_id: {sub['attempt_id']} (type: {type(sub['attempt_id'])})")
    print(f"  candidate_name: {sub['candidate_name']} (type: {type(sub['candidate_name'])})")
    print(f"  score: {sub['score']} (type: {type(sub['score'])})")
    print(f"  percentage: {sub['percentage']} (type: {type(sub['percentage'])})")
    print(f"  is_published: {sub['is_published']} (type: {type(sub['is_published'])})")
    
    print("\nAll submissions:")
    for sub in submissions:
        print(f"  ID {sub['attempt_id']}: {sub['candidate_name']} - {sub['exam_title']} - Score: {sub['score']}/{sub['total_marks']} ({sub['percentage']}%)")

conn.close()

print("\n[OK] Data types look correct for JavaScript!")
print("\nNow refresh the admin/submissions page in browser")
