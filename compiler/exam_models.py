"""
Database models for exam management system
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ExamDatabase:
    """Database manager for exam system"""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = str(Path(__file__).parent / 'exam_system.db')
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Exams table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exams (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    exam_type TEXT NOT NULL,  -- 'mcq', 'reasoning', 'programming'
                    duration INTEGER NOT NULL,  -- in minutes
                    total_marks INTEGER NOT NULL,
                    created_by TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')
            
            # Questions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id INTEGER NOT NULL,
                    question_type TEXT NOT NULL,  -- 'mcq', 'reasoning', 'programming'
                    question_text TEXT NOT NULL,
                    options TEXT,  -- JSON for MCQ options
                    correct_answer TEXT,
                    explanation TEXT,
                    marks INTEGER DEFAULT 1,
                    difficulty TEXT DEFAULT 'medium',  -- 'easy', 'medium', 'hard'
                    FOREIGN KEY (exam_id) REFERENCES exams (id)
                )
            ''')
            
            # Exam attempts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exam_attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id INTEGER NOT NULL,
                    candidate_username TEXT NOT NULL,
                    candidate_name TEXT,
                    candidate_email TEXT,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    score INTEGER DEFAULT 0,
                    total_marks INTEGER DEFAULT 0,
                    percentage REAL DEFAULT 0,
                    status TEXT DEFAULT 'in_progress',  -- 'in_progress', 'completed', 'abandoned'
                    session_id TEXT,
                    video_file TEXT,
                    audio_file TEXT,
                    cheating_incidents TEXT,  -- JSON
                    FOREIGN KEY (exam_id) REFERENCES exams (id)
                )
            ''')
            
            # Answers table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    attempt_id INTEGER NOT NULL,
                    question_id INTEGER NOT NULL,
                    answer_text TEXT,
                    is_correct BOOLEAN DEFAULT 0,
                    marks_awarded INTEGER DEFAULT 0,
                    time_taken INTEGER,  -- in seconds
                    FOREIGN KEY (attempt_id) REFERENCES exam_attempts (id),
                    FOREIGN KEY (question_id) REFERENCES questions (id)
                )
            ''')
            
            # Analytics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id INTEGER NOT NULL,
                    question_id INTEGER,
                    metric_name TEXT NOT NULL,
                    metric_value REAL,
                    metadata TEXT,  -- JSON
                    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (exam_id) REFERENCES exams (id),
                    FOREIGN KEY (question_id) REFERENCES questions (id)
                )
            ''')
            
            conn.commit()
            logger.info("Database initialized successfully")

class ExamManager:
    """Manager for exam operations"""
    
    def __init__(self):
        self.db = ExamDatabase()
    
    def create_exam(self, title: str, description: str, exam_type: str, 
                   duration: int, total_marks: int, created_by: str) -> int:
        """Create a new exam"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exams (title, description, exam_type, duration, total_marks, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, description, exam_type, duration, total_marks, created_by))
            exam_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Created exam: {title} (ID: {exam_id})")
            return exam_id
    
    def add_question(self, exam_id: int, question_type: str, question_text: str,
                    options: List[str] = None, correct_answer: str = None,
                    explanation: str = None, marks: int = 1, difficulty: str = 'medium') -> int:
        """Add a question to an exam"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            options_json = json.dumps(options) if options else None
            cursor.execute('''
                INSERT INTO questions (exam_id, question_type, question_text, options, 
                                     correct_answer, explanation, marks, difficulty)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (exam_id, question_type, question_text, options_json, 
                  correct_answer, explanation, marks, difficulty))
            question_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Added question to exam {exam_id}: {question_id}")
            return question_id
    
    def get_exam(self, exam_id: int) -> Dict[str, Any]:
        """Get exam details with questions"""
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get exam details
            cursor.execute('SELECT * FROM exams WHERE id = ?', (exam_id,))
            exam = cursor.fetchone()
            if not exam:
                return None
            
            # Get questions
            cursor.execute('SELECT * FROM questions WHERE exam_id = ? ORDER BY id', (exam_id,))
            questions = cursor.fetchall()
            
            exam_dict = dict(exam)
            exam_dict['questions'] = []
            for q in questions:
                question_dict = dict(q)
                if question_dict['options']:
                    question_dict['options'] = json.loads(question_dict['options'])
                exam_dict['questions'].append(question_dict)
            
            return exam_dict
    
    def get_all_exams(self) -> List[Dict[str, Any]]:
        """Get all exams"""
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM exams ORDER BY created_at DESC')
            exams = cursor.fetchall()
            return [dict(exam) for exam in exams]
    
    def start_exam_attempt(self, exam_id: int, candidate_username: str, 
                          candidate_name: str, candidate_email: str, session_id: str) -> int:
        """Start a new exam attempt"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exam_attempts (exam_id, candidate_username, candidate_name, 
                                         candidate_email, session_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (exam_id, candidate_username, candidate_name, candidate_email, session_id))
            attempt_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Started exam attempt: {attempt_id}")
            return attempt_id
    
    def submit_answer(self, attempt_id: int, question_id: int, answer_text: str, 
                     time_taken: int = 0) -> bool:
        """Submit an answer for a question"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            # Get correct answer
            cursor.execute('SELECT correct_answer, marks FROM questions WHERE id = ?', (question_id,))
            result = cursor.fetchone()
            if not result:
                return False
            
            correct_answer, marks = result
            is_correct = answer_text.strip().lower() == correct_answer.strip().lower()
            marks_awarded = marks if is_correct else 0
            
            # Insert or update answer
            cursor.execute('''
                INSERT OR REPLACE INTO answers (attempt_id, question_id, answer_text, 
                                              is_correct, marks_awarded, time_taken)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (attempt_id, question_id, answer_text, is_correct, marks_awarded, time_taken))
            
            conn.commit()
            return True
    
    def complete_exam_attempt(self, attempt_id: int, video_file: str = None, 
                             audio_file: str = None, cheating_incidents: List[Dict] = None) -> Dict[str, Any]:
        """Complete an exam attempt and calculate score"""
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Calculate score
            cursor.execute('''
                SELECT SUM(marks_awarded) as score, COUNT(*) as answered
                FROM answers WHERE attempt_id = ?
            ''', (attempt_id,))
            result = cursor.fetchone()
            score = result['score'] or 0
            
            # Get total marks
            cursor.execute('''
                SELECT e.total_marks FROM exam_attempts ea
                JOIN exams e ON ea.exam_id = e.id
                WHERE ea.id = ?
            ''', (attempt_id,))
            total_marks = cursor.fetchone()['total_marks']
            
            percentage = (score / total_marks * 100) if total_marks > 0 else 0
            
            # Update attempt
            cheating_json = json.dumps(cheating_incidents) if cheating_incidents else None
            cursor.execute('''
                UPDATE exam_attempts 
                SET end_time = CURRENT_TIMESTAMP, score = ?, total_marks = ?, 
                    percentage = ?, status = 'completed', video_file = ?, 
                    audio_file = ?, cheating_incidents = ?
                WHERE id = ?
            ''', (score, total_marks, percentage, video_file, audio_file, cheating_json, attempt_id))
            
            conn.commit()
            
            return {
                'attempt_id': attempt_id,
                'score': score,
                'total_marks': total_marks,
                'percentage': percentage
            }
    
    def get_exam_results(self, exam_id: int) -> List[Dict[str, Any]]:
        """Get all results for an exam"""
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM exam_attempts 
                WHERE exam_id = ? AND status = 'completed'
                ORDER BY percentage DESC
            ''', (exam_id,))
            results = cursor.fetchall()
            return [dict(result) for result in results]
    
    def get_analytics_data(self, exam_id: int) -> Dict[str, Any]:
        """Get analytics data for an exam"""
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Basic stats
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_attempts,
                    AVG(percentage) as avg_percentage,
                    MAX(percentage) as max_percentage,
                    MIN(percentage) as min_percentage,
                    AVG(score) as avg_score
                FROM exam_attempts 
                WHERE exam_id = ? AND status = 'completed'
            ''', (exam_id,))
            stats = dict(cursor.fetchone())
            
            # Question-wise analysis
            cursor.execute('''
                SELECT 
                    q.id, q.question_text, q.difficulty,
                    COUNT(a.id) as total_answers,
                    SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) as correct_answers,
                    AVG(a.time_taken) as avg_time_taken
                FROM questions q
                LEFT JOIN answers a ON q.id = a.question_id
                LEFT JOIN exam_attempts ea ON a.attempt_id = ea.id
                WHERE q.exam_id = ? AND (ea.status = 'completed' OR ea.status IS NULL)
                GROUP BY q.id
                ORDER BY q.id
            ''', (exam_id,))
            questions_analysis = [dict(row) for row in cursor.fetchall()]
            
            # Calculate accuracy for each question
            for q in questions_analysis:
                if q['total_answers'] > 0:
                    q['accuracy'] = (q['correct_answers'] / q['total_answers']) * 100
                else:
                    q['accuracy'] = 0
            
            return {
                'stats': stats,
                'questions_analysis': questions_analysis
            }

# Initialize global exam manager
exam_manager = ExamManager()
