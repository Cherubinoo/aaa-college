import sys
import os

print("Checking all imports and file connectivity...\n")

# Check main modules
modules_to_check = [
    ('Flask', 'flask'),
    ('OpenCV', 'cv2'),
    ('NumPy', 'numpy'),
    ('MediaPipe', 'mediapipe'),
    ('MySQL Connector', 'mysql.connector'),
    ('PyAudio', 'pyaudio'),
    ('Librosa', 'librosa'),
    ('ReportLab', 'reportlab'),
    ('spaCy', 'spacy'),
]

print("--- Checking Python Modules ---")
for name, module in modules_to_check:
    try:
        __import__(module)
        print(f"[OK] {name}")
    except ImportError as e:
        print(f"[ERROR] {name} - {e}")

# Check custom modules
print("\n--- Checking Custom Modules ---")
custom_modules = [
    'compiler.exam_models',
    'compiler.face_mesh_detector',
    'compiler.video_processing',
    'compiler.audio_processing',
    'compiler.advanced_audio_analyzer',
    'compiler.ollama_integration',
    'compiler.exam_analysis',
    'compiler.pdf_generator',
]

for module in custom_modules:
    try:
        __import__(module)
        print(f"[OK] {module}")
    except Exception as e:
        print(f"[ERROR] {module} - {e}")

# Check critical files exist
print("\n--- Checking Critical Files ---")
files_to_check = [
    'app.py',
    'compiler/exam_models.py',
    'compiler/face_mesh_detector.py',
    'compiler/video_processing.py',
    'compiler/audio_processing.py',
    'compiler/advanced_audio_analyzer.py',
    'compiler/ollama_integration.py',
    'compiler/exam_analysis.py',
    'compiler/pdf_generator.py',
    'static/script.js',
    'static/anti_cheating.js',
    'static/style.css',
]

for file_path in files_to_check:
    if os.path.exists(file_path):
        size = os.path.getsize(file_path)
        print(f"[OK] {file_path} ({size} bytes)")
    else:
        print(f"[ERROR] {file_path} - NOT FOUND")

# Check directories
print("\n--- Checking Directories ---")
dirs_to_check = [
    'compiler',
    'compiler/templates',
    'compiler/recordings',
    'compiler/monitoring_logs',
    'static',
]

for dir_path in dirs_to_check:
    if os.path.exists(dir_path):
        count = len(os.listdir(dir_path)) if os.path.isdir(dir_path) else 0
        print(f"[OK] {dir_path}/ ({count} items)")
    else:
        print(f"[WARNING] {dir_path}/ - NOT FOUND (will be created)")

print("\n[OK] Import and file connectivity check complete!")
