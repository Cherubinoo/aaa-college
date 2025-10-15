import mysql.connector

# Direct test of the submissions query
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='exam_system'
)

cursor = conn.cursor(dictionary=True)

print("Testing submissions query (same as API)...\n")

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
    print("Sample submission:")
    for key, value in submissions[0].items():
        print(f"  {key}: {value}")
else:
    print("[WARNING] No submissions found!")
    print("\nChecking why...")
    
    cursor.execute("SELECT id, status, end_time FROM exam_attempts")
    attempts = cursor.fetchall()
    print(f"\nAll attempts ({len(attempts)}):")
    for attempt in attempts:
        print(f"  ID: {attempt['id']}, Status: {attempt['status']}, End: {attempt['end_time']}")

conn.close()

print("\n[OK] API query test complete!")
