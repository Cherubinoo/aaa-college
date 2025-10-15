"""
Database models for exam management system
"""

import json
import mysql.connector
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# MySQL Configuration - Hardcoded for XAMPP
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',  # Empty password for default XAMPP
    'database': 'exam_system',
    'charset': 'utf8mb4',
    'autocommit': True
}

class ExamDatabase:
    """Database manager for exam system using MySQL"""
    
    def __init__(self, db_path: str = None):
        # db_path is ignored, using MySQL instead
        self.mysql_config = MYSQL_CONFIG
        logger.info(f"Using MySQL database: {self.mysql_config['database']} at {self.mysql_config['host']}")
        self.init_database()
    
    def get_connection(self):
        """Get MySQL connection"""
        try:
            conn = mysql.connector.connect(**self.mysql_config)
            return conn
        except Exception as e:
            logger.error(f"Error connecting to MySQL: {e}")
            logger.error("Make sure XAMPP MySQL is running!")
            raise
    
    def init_database(self):
        """Initialize database - tables should already exist from SQL script"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            # Just verify connection works
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            conn.close()
            logger.info("✅ MySQL connection verified!")
        except Exception as e:
            logger.error(f"❌ Cannot connect to MySQL: {e}")
            logger.error("Please ensure:")
            logger.error("1. XAMPP MySQL is running")
            logger.error("2. Database 'exam_system' exists")
            logger.error("3. Tables are created (run SQL script in phpMyAdmin)")

class ExamManager:
    """Manager for exam operations"""
    
    def __init__(self):
        self.db = ExamDatabase()
    
    def create_exam(self, title: str, description: str, exam_type: str, 
                   duration: int, total_marks: int, created_by: str) -> int:
        """Create a new exam"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exams (title, description, exam_type, duration, total_marks, created_by)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (title, description, exam_type, duration, total_marks, created_by))
            exam_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Created exam: {title} (ID: {exam_id})")
            return exam_id
    
    def add_question(self, exam_id: int, question_type: str, question_text: str,
                    options: List[str] = None, correct_answer: str = None,
                    explanation: str = None, marks: int = 1, difficulty: str = 'medium') -> int:
        """Add a question to an exam"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            options_json = json.dumps(options) if options else None
            cursor.execute('''
                INSERT INTO questions (exam_id, question_type, question_text, options, 
                                     correct_answer, explanation, marks, difficulty)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ''', (exam_id, question_type, question_text, options_json, 
                  correct_answer, explanation, marks, difficulty))
            question_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Added question to exam {exam_id}: {question_id}")
            return question_id
    
    def get_exam(self, exam_id: int) -> Dict[str, Any]:
        """Get exam details with questions"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get exam details
        cursor.execute('SELECT * FROM exams WHERE id = %s', (exam_id,))
        exam = cursor.fetchone()
        if not exam:
            cursor.close()
            conn.close()
            return None
        
        # Get questions
        cursor.execute('SELECT * FROM questions WHERE exam_id = %s ORDER BY id', (exam_id,))
        questions = cursor.fetchall()
        
        exam_dict = exam.copy()
        exam_dict['questions'] = []
        for q in questions:
            question_dict = q.copy()
            if question_dict.get('options'):
                question_dict['options'] = json.loads(question_dict['options'])
            exam_dict['questions'].append(question_dict)
        
        cursor.close()
        conn.close()
        logger.info(f"✅ Retrieved exam {exam_id} with {len(questions)} questions")
        return exam_dict
    
    def get_all_exams(self) -> List[Dict[str, Any]]:
        """Get all exams"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM exams WHERE is_active = 1 ORDER BY created_at DESC')
        exams = cursor.fetchall()
        cursor.close()
        conn.close()
        logger.info(f"✅ Retrieved {len(exams)} exams from MySQL")
        return exams
    
    def start_exam_attempt(self, exam_id: int, candidate_username: str, 
                          candidate_name: str, candidate_email: str, session_id: str) -> int:
        """Start a new exam attempt"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO exam_attempts (exam_id, candidate_username, candidate_name, 
                                         candidate_email, session_id)
                VALUES (%s, %s, %s, %s, %s)
            ''', (exam_id, candidate_username, candidate_name, candidate_email, session_id))
            attempt_id = cursor.lastrowid
            conn.commit()
            logger.info(f"Started exam attempt: {attempt_id}")
            return attempt_id
    
    def submit_answer(self, attempt_id: int, question_id: int, answer_text: str, 
                     time_taken: int = 0) -> bool:
        """Submit an answer for a question"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get correct answer
            cursor.execute('SELECT correct_answer, marks FROM questions WHERE id = %s', (question_id,))
            result = cursor.fetchone()
            if not result:
                return False
            
            correct_answer, marks = result
            is_correct = answer_text.strip().lower() == correct_answer.strip().lower()
            marks_awarded = marks if is_correct else 0
            
            # Insert or update answer
            cursor.execute('''
                REPLACE INTO exam_answers (attempt_id, question_id, answer_text, 
                                              is_correct, marks_obtained, time_taken)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (attempt_id, question_id, answer_text, is_correct, marks_awarded, time_taken))
            
            conn.commit()
            return True
    
    def complete_exam_attempt(self, attempt_id: int, video_file: str = None, 
                             audio_file: str = None, cheating_incidents: List[Dict] = None) -> Dict[str, Any]:
        """Complete an exam attempt and calculate score"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Calculate score
        cursor.execute('''
            SELECT SUM(marks_obtained) as score, COUNT(*) as answered
            FROM exam_answers WHERE attempt_id = %s
        ''', (attempt_id,))
        result = cursor.fetchone()
        score = result['score'] or 0
        
        # Get total marks
        cursor.execute('''
            SELECT e.total_marks FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.id = %s
        ''', (attempt_id,))
        total_marks = cursor.fetchone()['total_marks']
        
        percentage = (score / total_marks * 100) if total_marks > 0 else 0
        
        # Update attempt
        cheating_json = json.dumps(cheating_incidents) if cheating_incidents else None
        cursor.execute('''
            UPDATE exam_attempts 
            SET end_time = CURRENT_TIMESTAMP, score = %s, total_marks = %s, 
                percentage = %s, status = 'completed', video_file = %s, 
                audio_file = %s, cheating_log = %s
            WHERE id = %s
        ''', (score, total_marks, percentage, video_file, audio_file, cheating_json, attempt_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ Completed exam attempt {attempt_id}: {score}/{total_marks} ({percentage:.1f}%)")
        
        return {
            'attempt_id': attempt_id,
            'score': score,
            'total_marks': total_marks,
            'percentage': percentage
        }
    
    def get_exam_results(self, exam_id: int) -> List[Dict[str, Any]]:
        """Get all results for an exam"""
        with self.db.get_connection() as conn:
            
            cursor = conn.cursor(dictionary=True)
            cursor.execute('''
                SELECT 
                    ea.*,
                    e.title as exam_title,
                    e.exam_type,
                    e.total_marks
                FROM exam_attempts ea
                JOIN exams e ON ea.exam_id = e.id
                WHERE ea.exam_id = %s AND ea.status = 'completed'
                ORDER BY ea.end_time DESC
            ''', (exam_id,))
            results = cursor.fetchall()
            cursor.close()
            logger.info(f"Retrieved {len(results)} completed exam attempts for exam {exam_id}")
            return results
    
    def get_analytics_data(self, exam_id: int) -> Dict[str, Any]:
        """Get analytics data for an exam"""
        with self.db.get_connection() as conn:
            
            cursor = conn.cursor(dictionary=True)
            
            # Basic stats
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_attempts,
                    AVG(percentage) as avg_percentage,
                    MAX(percentage) as max_percentage,
                    MIN(percentage) as min_percentage,
                    AVG(score) as avg_score
                FROM exam_attempts 
                WHERE exam_id = %s AND status = 'completed'
            ''', (exam_id,))
            stats = cursor.fetchone()
            if not stats:
                stats = {
                    'total_attempts': 0,
                    'avg_percentage': 0,
                    'max_percentage': 0,
                    'min_percentage': 0,
                    'avg_score': 0
                }
            
            # Question-wise analysis
            cursor.execute('''
                SELECT 
                    q.id, q.question_text, q.difficulty,
                    COUNT(a.id) as total_answers,
                    SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) as correct_answers,
                    AVG(a.time_taken) as avg_time_taken
                FROM questions q
                LEFT JOIN exam_answers a ON q.id = a.question_id
                LEFT JOIN exam_attempts ea ON a.attempt_id = ea.id
                WHERE q.exam_id = %s AND (ea.status = 'completed' OR ea.status IS NULL)
                GROUP BY q.id
                ORDER BY q.id
            ''', (exam_id,))
            questions_analysis = cursor.fetchall()
            
            # Calculate accuracy for each question
            for q in questions_analysis:
                if q['total_answers'] and q['total_answers'] > 0:
                    q['accuracy'] = (q['correct_answers'] / q['total_answers']) * 100
                else:
                    q['accuracy'] = 0
            
            cursor.close()
            
            return {
                'stats': stats,
                'questions_analysis': questions_analysis
            }
    
    def create_candidate(self, username: str, password: str, name: str, 
                        email: str, phone: str = None) -> int:
        """Create a new candidate"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO candidates (username, password, name, email, phone)
                VALUES (%s, %s, %s, %s, %s)
            ''', (username, password, name, email, phone))
            candidate_id = cursor.lastrowid
            conn.commit()
            logger.info(f"✅ Created candidate: {username} (ID: {candidate_id}) in MySQL")
            cursor.close()
            conn.close()
            return candidate_id
        except mysql.connector.IntegrityError:
            logger.error(f"❌ Candidate with username {username} already exists")
            cursor.close()
            conn.close()
            return -1
        except Exception as e:
            logger.error(f"❌ Error creating candidate: {e}")
            cursor.close()
            conn.close()
            return -1
    
    def get_all_candidates(self) -> List[Dict[str, Any]]:
        """Get all candidates"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM candidates WHERE is_active = 1 ORDER BY created_at DESC')
        candidates = cursor.fetchall()
        cursor.close()
        conn.close()
        logger.info(f"✅ Retrieved {len(candidates)} candidates from MySQL")
        return candidates
    
    def allocate_exam_to_candidate(self, exam_id: int, candidate_username: str, 
                                   allocated_by: str) -> bool:
        """Allocate an exam to a candidate"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO exam_allocations (exam_id, candidate_username, allocated_by)
                    VALUES (%s, %s, %s)
                ''', (exam_id, candidate_username, allocated_by))
                conn.commit()
                logger.info(f"Allocated exam {exam_id} to candidate {candidate_username}")
                return True
            except mysql.connector.IntegrityError:
                logger.warning(f"Exam {exam_id} already allocated to {candidate_username}")
                return False
    
    def get_candidate_allocated_exams(self, candidate_username: str) -> List[Dict[str, Any]]:
        """Get all exams allocated to a candidate with completion status"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT e.*, 
                   ea.allocated_at,
                   CASE 
                       WHEN EXISTS (
                           SELECT 1 FROM exam_attempts eat 
                           WHERE eat.exam_id = e.id 
                           AND eat.candidate_username = %s 
                           AND eat.status = 'completed'
                       ) THEN 1 
                       ELSE 0 
                   END as is_completed
            FROM exams e
            JOIN exam_allocations ea ON e.id = ea.exam_id
            WHERE ea.candidate_username = %s AND ea.is_active = 1 AND e.is_published = 1
            ORDER BY ea.allocated_at DESC
        ''', (candidate_username, candidate_username))
        exams = cursor.fetchall()
        cursor.close()
        conn.close()
        logger.info(f"✅ Retrieved {len(exams)} allocated exams for candidate: {candidate_username}")
        return exams
    
    def get_exam_allocations(self, exam_id: int) -> List[Dict[str, Any]]:
        """Get all candidates allocated to an exam"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT c.*, ea.allocated_at, ea.allocated_by
            FROM candidates c
            JOIN exam_allocations ea ON c.username = ea.candidate_username
            WHERE ea.exam_id = %s AND ea.is_active = 1
            ORDER BY ea.allocated_at DESC
        ''', (exam_id,))
        allocations = cursor.fetchall()
        cursor.close()
        conn.close()
        logger.info(f"✅ Retrieved {len(allocations)} allocations for exam: {exam_id}")
        return allocations
    
    def save_chat_message(self, admin_username: str, question: str, 
                         answer: str = None, context: Dict = None) -> int:
        """Save admin chat message"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            context_json = json.dumps(context) if context else None
            cursor.execute('''
                INSERT INTO admin_chat (admin_username, question, answer, context)
                VALUES (%s, %s, %s, %s)
            ''', (admin_username, question, answer, context_json))
            chat_id = cursor.lastrowid
            conn.commit()
            return chat_id
    
    def get_chat_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get admin chat history"""
        with self.db.get_connection() as conn:
            
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM admin_chat 
                ORDER BY asked_at DESC LIMIT %s
            ''', (limit,))
            chats = cursor.fetchall()
            result = []
            for chat in chats:
                chat_dict = dict(chat)
                if chat_dict['context']:
                    chat_dict['context'] = json.loads(chat_dict['context'])
                result.append(chat_dict)
            return result
    
    def log_email(self, recipient_email: str, subject: str, body: str, 
                  exam_id: int = None, attempt_id: int = None, status: str = 'sent') -> int:
        """Log sent email"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO email_logs (recipient_email, subject, body, exam_id, attempt_id, status)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (recipient_email, subject, body, exam_id, attempt_id, status))
            log_id = cursor.lastrowid
            conn.commit()
            return log_id
    
    def get_email_logs(self, exam_id: int = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get email logs"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        if exam_id:
            cursor.execute('''
                SELECT * FROM email_logs 
                WHERE exam_id = %s
                ORDER BY sent_at DESC LIMIT %s
            ''', (exam_id, limit))
        else:
            cursor.execute('''
                SELECT * FROM email_logs 
                ORDER BY sent_at DESC LIMIT %s
            ''', (limit,))
        
        logs = cursor.fetchall()
        cursor.close()
        conn.close()
        return logs
    
    def get_candidate_attempts(self, candidate_username: str) -> List[Dict[str, Any]]:
        """Get all exam attempts by a candidate"""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT ea.*, e.title as exam_title, e.exam_type, e.total_marks
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.candidate_username = %s AND ea.status = 'completed'
            ORDER BY ea.end_time DESC
        ''', (candidate_username,))
        attempts = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Process attempts
        result = []
        for attempt in attempts:
            # Parse JSON fields if they exist
            if attempt.get('cheating_incidents') and isinstance(attempt['cheating_incidents'], str):
                try:
                    attempt['cheating_incidents'] = json.loads(attempt['cheating_incidents'])
                except:
                    attempt['cheating_incidents'] = []
            result.append(attempt)
        
        logger.info(f"Retrieved {len(result)} exam attempts for candidate: {candidate_username}")
        return result
    
    def publish_exam(self, exam_id: int) -> bool:
        """Publish an exam to make it available to candidates"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE exams 
                SET is_published = 1, published_at = CURRENT_TIMESTAMP
                WHERE id = %s
            ''', (exam_id,))
            conn.commit()
            logger.info(f"Published exam {exam_id}")
            return cursor.rowcount > 0
    
    def unpublish_exam(self, exam_id: int) -> bool:
        """Unpublish an exam"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE exams 
                SET is_published = 0, published_at = NULL
                WHERE id = %s
            ''', (exam_id,))
            conn.commit()
            logger.info(f"Unpublished exam {exam_id}")
            return cursor.rowcount > 0
    
    def delete_exam(self, exam_id: int) -> bool:
        """Soft delete an exam by marking it inactive"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE exams 
                SET is_active = 0
                WHERE id = %s
            ''', (exam_id,))
            conn.commit()
            logger.info(f"Deleted exam {exam_id}")
            return cursor.rowcount > 0
    
    def save_chatbot_session(self, session_id: str, user_type: str, username: str,
                            message: str, response: str, context_data: Dict = None) -> int:
        """Save chatbot conversation to database"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            context_json = json.dumps(context_data) if context_data else None
            cursor.execute('''
                INSERT INTO chatbot_sessions (session_id, user_type, username, message, response, context_data)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (session_id, user_type, username, message, response, context_json))
            session_log_id = cursor.lastrowid
            conn.commit()
            return session_log_id
    
    def get_chatbot_history(self, session_id: str = None, username: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chatbot conversation history"""
        with self.db.get_connection() as conn:
            
            cursor = conn.cursor()
            
            if session_id:
                cursor.execute('''
                    SELECT * FROM chatbot_sessions 
                    WHERE session_id = %s
                    ORDER BY created_at DESC LIMIT %s
                ''', (session_id, limit))
            elif username:
                cursor.execute('''
                    SELECT * FROM chatbot_sessions 
                    WHERE username = %s
                    ORDER BY created_at DESC LIMIT %s
                ''', (username, limit))
            else:
                cursor.execute('''
                    SELECT * FROM chatbot_sessions 
                    ORDER BY created_at DESC LIMIT %s
                ''', (limit,))
            
            sessions = cursor.fetchall()
            result = []
            for session in sessions:
                session_dict = dict(session)
                if session_dict['context_data']:
                    session_dict['context_data'] = json.loads(session_dict['context_data'])
                result.append(session_dict)
            return result
    
    def get_chatbot_context(self) -> Dict[str, Any]:
        """Get comprehensive context for chatbot (all exams, candidates, results)"""
        with self.db.get_connection() as conn:
            
            cursor = conn.cursor()
            
            # Get all exams summary
            cursor.execute('''
                SELECT id, title, exam_type, duration, total_marks, is_published, created_at
                FROM exams WHERE is_active = 1
            ''')
            exams = [dict(row) for row in cursor.fetchall()]
            
            # Get all candidates summary
            cursor.execute('''
                SELECT id, username, name, email, created_at
                FROM candidates WHERE is_active = 1
            ''')
            candidates = [dict(row) for row in cursor.fetchall()]
            
            # Get recent exam attempts
            cursor.execute('''
                SELECT ea.id, ea.exam_id, ea.candidate_username, ea.score, ea.percentage, ea.status
                FROM exam_attempts ea
                WHERE ea.status = 'completed'
                ORDER BY ea.end_time DESC LIMIT 20
            ''')
            recent_attempts = [dict(row) for row in cursor.fetchall()]
            
            return {
                'exams': exams,
                'candidates': candidates,
                'recent_attempts': recent_attempts,
                'total_exams': len(exams),
                'total_candidates': len(candidates),
                'total_attempts': len(recent_attempts)
            }

# Initialize global exam manager
exam_manager = ExamManager()
