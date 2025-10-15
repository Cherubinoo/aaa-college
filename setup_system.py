"""
Setup script for the enhanced exam monitoring system
Run this script to initialize the database and create sample data
"""

import os
import sys
from pathlib import Path

# Add compiler directory to path
sys.path.append(str(Path(__file__).parent / 'compiler'))

from compiler.exam_models import exam_manager
from compiler.ollama_integration import ollama_generator
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_exams():
    """Create sample exams for demonstration"""
    logger.info("Creating sample exams...")
    
    # Sample MCQ Exam
    mcq_exam_id = exam_manager.create_exam(
        title="Python Fundamentals MCQ",
        description="Test your knowledge of Python programming basics",
        exam_type="mcq",
        duration=30,
        total_marks=10,
        created_by="admin"
    )
    
    # Add MCQ questions
    mcq_questions = [
        {
            "question_text": "What is the correct way to create a list in Python?",
            "options": ["list = []", "list = {}", "list = ()", "list = <>"],
            "correct_answer": "A",
            "explanation": "Square brackets [] are used to create lists in Python",
            "difficulty": "easy"
        },
        {
            "question_text": "Which of the following is a mutable data type in Python?",
            "options": ["tuple", "string", "list", "integer"],
            "correct_answer": "C",
            "explanation": "Lists are mutable, meaning they can be modified after creation",
            "difficulty": "medium"
        },
        {
            "question_text": "What does the 'len()' function return?",
            "options": ["The length of an object", "The type of an object", "The value of an object", "The memory address"],
            "correct_answer": "A",
            "explanation": "len() returns the number of items in an object",
            "difficulty": "easy"
        }
    ]
    
    for q in mcq_questions:
        exam_manager.add_question(
            exam_id=mcq_exam_id,
            question_type="mcq",
            question_text=q["question_text"],
            options=q["options"],
            correct_answer=q["correct_answer"],
            explanation=q["explanation"],
            marks=1,
            difficulty=q["difficulty"]
        )
    
    # Sample Programming Exam
    prog_exam_id = exam_manager.create_exam(
        title="Basic Programming Challenges",
        description="Solve programming problems using Python",
        exam_type="programming",
        duration=60,
        total_marks=20,
        created_by="admin"
    )
    
    # Add programming questions
    prog_questions = [
        {
            "question_text": "Write a function that calculates the factorial of a number",
            "function_name": "factorial",
            "test_cases": [
                {"input": "(5)", "expected": 120, "description": "Factorial of 5"},
                {"input": "(0)", "expected": 1, "description": "Factorial of 0"},
                {"input": "(3)", "expected": 6, "description": "Factorial of 3"}
            ],
            "starter_code": "def factorial(n):\n    # Write your code here\n    pass",
            "marks": 5,
            "difficulty": "medium"
        },
        {
            "question_text": "Write a function that checks if a string is a palindrome",
            "function_name": "is_palindrome",
            "test_cases": [
                {"input": "('racecar')", "expected": True, "description": "Palindrome string"},
                {"input": "('hello')", "expected": False, "description": "Non-palindrome string"},
                {"input": "('A man a plan a canal Panama')", "expected": True, "description": "Palindrome with spaces"}
            ],
            "starter_code": "def is_palindrome(s):\n    # Write your code here\n    pass",
            "marks": 5,
            "difficulty": "medium"
        }
    ]
    
    for q in prog_questions:
        exam_manager.add_question(
            exam_id=prog_exam_id,
            question_type="programming",
            question_text=q["question_text"],
            options=None,
            correct_answer=q["function_name"],
            explanation=None,
            marks=q["marks"],
            difficulty=q["difficulty"]
        )
    
    # Sample Reasoning Exam
    reasoning_exam_id = exam_manager.create_exam(
        title="Logical Reasoning Test",
        description="Test your logical thinking and reasoning abilities",
        exam_type="reasoning",
        duration=45,
        total_marks=15,
        created_by="admin"
    )
    
    # Add reasoning questions
    reasoning_questions = [
        {
            "question_text": "If all cats are animals, and some animals are pets, can we conclude that all cats are pets?",
            "correct_answer": "No, we cannot conclude that all cats are pets. While all cats are animals, and some animals are pets, this doesn't mean all cats are pets.",
            "explanation": "This is a logical fallacy. The premises don't provide enough information to make this conclusion.",
            "marks": 3,
            "difficulty": "medium"
        },
        {
            "question_text": "A train leaves Station A at 2:00 PM traveling at 60 mph. Another train leaves Station B at 3:00 PM traveling at 80 mph toward Station A. If the stations are 280 miles apart, at what time will the trains meet?",
            "correct_answer": "The trains will meet at 5:00 PM. The first train travels for 3 hours (180 miles) and the second train travels for 2 hours (160 miles), totaling 340 miles, but they need to cover 280 miles between stations.",
            "explanation": "This requires calculating relative speeds and meeting times.",
            "marks": 4,
            "difficulty": "hard"
        }
    ]
    
    for q in reasoning_questions:
        exam_manager.add_question(
            exam_id=reasoning_exam_id,
            question_type="reasoning",
            question_text=q["question_text"],
            options=None,
            correct_answer=q["correct_answer"],
            explanation=q["explanation"],
            marks=q["marks"],
            difficulty=q["difficulty"]
        )
    
    logger.info(f"Created sample exams: MCQ (ID: {mcq_exam_id}), Programming (ID: {prog_exam_id}), Reasoning (ID: {reasoning_exam_id})")
    return [mcq_exam_id, prog_exam_id, reasoning_exam_id]

def create_sample_results():
    """Create sample exam results for demonstration"""
    logger.info("Creating sample exam results...")
    
    # Get all exams
    exams = exam_manager.get_all_exams()
    
    if not exams:
        logger.warning("No exams found. Create exams first.")
        return
    
    # Sample candidates data
    candidates = [
        {"username": "candidate1", "name": "Candidate One", "email": "953623243097@ritrjpm.ac.in"},
        {"username": "candidate2", "name": "Candidate Two", "email": "953623243097@ritrjpm.ac.in"},
        {"username": "candidate3", "name": "Candidate Three", "email": "953623243097@ritrjpm.ac.in"}
    ]
    
    # Create sample attempts and results
    for exam in exams[:2]:  # Only for first 2 exams
        for i, candidate in enumerate(candidates):
            # Start exam attempt
            attempt_id = exam_manager.start_exam_attempt(
                exam_id=exam['id'],
                candidate_username=candidate['username'],
                candidate_name=candidate['name'],
                candidate_email=candidate['email'],
                session_id=f"session_{exam['id']}_{i+1}"
            )
            
            # Get exam questions
            exam_data = exam_manager.get_exam(exam['id'])
            
            # Simulate answers with varying performance
            correct_answers = 0
            total_questions = len(exam_data['questions'])
            
            for j, question in enumerate(exam_data['questions']):
                # Simulate different performance levels for different candidates
                if i == 0:  # Candidate 1 - high performer (80-90% correct)
                    is_correct = j < int(total_questions * 0.85)
                elif i == 1:  # Candidate 2 - medium performer (60-70% correct)
                    is_correct = j < int(total_questions * 0.65)
                else:  # Candidate 3 - lower performer (40-50% correct)
                    is_correct = j < int(total_questions * 0.45)
                
                if question['question_type'] == 'mcq':
                    answer = question['correct_answer'] if is_correct else 'B'  # Wrong answer
                elif question['question_type'] == 'programming':
                    answer = "def solution(): return True" if is_correct else "def solution(): return False"
                else:  # reasoning
                    answer = question['correct_answer'][:50] if is_correct else "Wrong reasoning"
                
                exam_manager.submit_answer(
                    attempt_id=attempt_id,
                    question_id=question['id'],
                    answer_text=answer,
                    time_taken=30 + (j * 10)  # Simulate time taken
                )
                
                if is_correct:
                    correct_answers += 1
            
            # Complete the exam attempt
            result = exam_manager.complete_exam_attempt(
                attempt_id=attempt_id,
                video_file=f"exam_recording_session_{exam['id']}_{i+1}.mp4",
                audio_file=f"exam_audio_session_{exam['id']}_{i+1}.wav",
                cheating_incidents=[] if i == 0 else [{"type": "suspicious_movement", "timestamp": "2025-01-15 12:30:00", "severity": "low"}]
            )
            
            logger.info(f"Created result for {candidate['name']} in exam {exam['title']}: {result['percentage']:.1f}%")

def check_ollama_setup():
    """Check if Ollama is properly set up"""
    logger.info("Checking Ollama setup...")
    
    if ollama_generator and ollama_generator.check_ollama_connection():
        logger.info("✅ Ollama is connected and ready")
        return True
    else:
        logger.warning("⚠️ Ollama is not available. AI report generation will be disabled.")
        logger.info("To enable AI reports:")
        logger.info("1. Install Ollama: https://ollama.ai/")
        logger.info("2. Run: ollama pull llama3:latest")
        logger.info("3. Start Ollama service")
        return False

def setup_directories():
    """Create necessary directories"""
    logger.info("Setting up directories...")
    
    directories = [
        "compiler/audio_recordings",
        "compiler/recordings", 
        "compiler/suspicious_audio",
        "compiler/suspicious_video",
        "static/snapshots"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"✅ Created directory: {directory}")

def main():
    """Main setup function"""
    print("🚀 Setting up Enhanced Exam Monitoring System")
    print("=" * 50)
    
    try:
        # Setup directories
        setup_directories()
        
        # Initialize database (this happens automatically when exam_manager is imported)
        logger.info("✅ Database initialized")
        
        # Check Ollama setup
        ollama_available = check_ollama_setup()
        
        # Create sample data
        exam_ids = create_sample_exams()
        create_sample_results()
        
        print("\n" + "=" * 50)
        print("✅ Setup completed successfully!")
        print("\n📋 What's been created:")
        print("• 3 sample exams (MCQ, Programming, Reasoning)")
        print("• Sample exam results for 3 candidates")
        print("• All necessary directories")
        print("• Database with proper schema")
        
        print("\n👥 Login Credentials:")
        print("• Admin: admin / admin123")
        print("• Candidate1: candidate1 / cand123")
        print("• Candidate2: candidate2 / cand123") 
        print("• Candidate3: candidate3 / cand123")
        print("• Developer: dev / dev123")
        
        print("\n🌐 Next Steps:")
        print("1. Run: python app.py")
        print("2. Open: http://localhost:5000")
        print("3. Login as admin to access the dashboard")
        
        if not ollama_available:
            print("\n⚠️ Optional: Install Ollama for AI-powered reports")
            print("   Visit: https://ollama.ai/")
        
        print("\n🎯 Features Available:")
        print("• Admin dashboard with 3D analytics")
        print("• Exam creation (MCQ, Reasoning, Programming)")
        print("• Result publishing with email notifications")
        print("• Video/Audio monitoring during exams")
        print("• AI-powered report generation (if Ollama is installed)")
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        print(f"\n❌ Setup failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 System is ready to use!")
    else:
        print("\n💥 Setup encountered errors. Please check the logs above.")
