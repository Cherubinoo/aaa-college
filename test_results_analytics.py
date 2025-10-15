"""
Test if results analytics data is available
"""
import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='exam_system'
)

cursor = conn.cursor(dictionary=True)

print("=" * 60)
print("TESTING RESULTS ANALYTICS DATA")
print("=" * 60)

# 1. Check if there are any exams
print("\n1. Available Exams:")
cursor.execute("SELECT id, title, exam_type FROM exams ORDER BY id DESC LIMIT 5")
exams = cursor.fetchall()
if exams:
    for exam in exams:
        print(f"   - ID {exam['id']}: {exam['title']} ({exam['exam_type']})")
else:
    print("   [ERROR] No exams found in database!")

# 2. Check if there are any exam attempts
print("\n2. Exam Attempts:")
cursor.execute("""
    SELECT id, exam_id, candidate_name, score, percentage, status 
    FROM exam_attempts 
    WHERE status = 'completed' 
    ORDER BY id DESC LIMIT 5
""")
attempts = cursor.fetchall()
if attempts:
    for attempt in attempts:
        print(f"   - Attempt {attempt['id']}: {attempt['candidate_name']} - Exam {attempt['exam_id']} - {attempt['score']} ({attempt['percentage']}%)")
else:
    print("   [ERROR] No completed exam attempts found!")

# 3. Test analytics for first exam
if exams:
    first_exam_id = exams[0]['id']
    print(f"\n3. Testing Analytics for Exam ID {first_exam_id}:")
    
    cursor.execute("""
        SELECT 
            COUNT(*) as total_attempts,
            AVG(score) as avg_score,
            AVG(percentage) as avg_percentage,
            MAX(percentage) as max_percentage,
            MIN(percentage) as min_percentage
        FROM exam_attempts 
        WHERE exam_id = %s AND status = 'completed'
    """, (first_exam_id,))
    
    stats = cursor.fetchone()
    if stats and stats['total_attempts'] > 0:
        print(f"   Total Attempts: {stats['total_attempts']}")
        print(f"   Avg Percentage: {stats['avg_percentage']}%")
        print(f"   Max Percentage: {stats['max_percentage']}%")
        print(f"   Min Percentage: {stats['min_percentage']}%")
        print("   [OK] Analytics data available!")
    else:
        print("   [ERROR] No attempts found for this exam")

conn.close()

print("\n" + "=" * 60)
print("SOLUTION:")
print("=" * 60)
print("If no data found:")
print("1. Create some exams")
print("2. Have candidates take the exams")
print("3. Complete at least one exam attempt")
print("4. Then refresh /results_analytics page")
print("\nIf data exists but graphs don't show:")
print("1. Open http://127.0.0.1:5000/results_analytics")
print("2. SELECT AN EXAM from dropdown")
print("3. Press F12 → Console tab")
print("4. Look for JavaScript errors")
print("5. Check Network tab for API errors")
