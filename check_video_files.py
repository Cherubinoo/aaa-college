import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='exam_system'
)

cursor = conn.cursor(dictionary=True)

# Check video files in database
cursor.execute("""
    SELECT id, candidate_username, video_file, audio_file 
    FROM exam_attempts 
    WHERE video_file IS NOT NULL OR audio_file IS NOT NULL
    ORDER BY id DESC LIMIT 5
""")

results = cursor.fetchall()

print("Video files in database:")
for row in results:
    print(f"ID {row['id']}: {row['candidate_username']}")
    print(f"  Video: {row['video_file']}")
    print(f"  Audio: {row['audio_file']}")
    print()

conn.close()

print("\nActual files on disk:")
import os
files = os.listdir('compiler/recordings')
for f in files:
    print(f"  {f}")
