"""
Database-Driven NLP Chatbot for Exam System
No external models - uses lightweight regex + database queries
"""

import re
import json
import logging
import mysql.connector
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class NLPChatbot:
    """Database-driven chatbot with lightweight NLP"""
    
    def __init__(self, db_config=None):
        """Initialize NLP chatbot"""
        self.db_config = db_config or {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'exam_system'
        }
        self.intent_patterns = self.load_intent_patterns()
        self.entity_patterns = self.load_entity_patterns()
        logger.info("✅ Database-driven chatbot initialized")
    
    def load_intent_patterns(self) -> Dict[str, List[str]]:
        """Load intent recognition patterns"""
        return {
            'greeting': [
                r'\b(hi|hello|hey|greetings|good\s+(morning|afternoon|evening))\b',
            ],
            'exam_count': [
                r'how\s+many\s+exams?',
                r'total\s+exams?',
                r'count.*exams?',
            ],
            'exam_list': [
                r'(list|show|display).*exams?',
                r'what\s+exams?',
            ],
            'exam_details': [
                r'(details?|info).*exam\s+\d+',
                r'tell.*about.*exam',
            ],
            'candidate_count': [
                r'how\s+many\s+(candidates?|students?)',
                r'total\s+(candidates?|students?)',
            ],
            'candidate_list': [
                r'(list|show).*candidates?',
                r'who.*candidates?',
            ],
            'results': [
                r'(recent|latest)\s+(results?|submissions?)',
                r'show.*results?',
            ],
            'average_score': [
                r'average\s+(score|percentage)',
                r'mean\s+score',
            ],
            'top_performers': [
                r'(best|top|highest).*performers?',
                r'who.*best',
                r'top\s+\d+',
            ],
            'pass_rate': [
                r'pass\s+rate',
                r'passing\s+percentage',
            ],
            'exam_results': [
                r'results?\s+for\s+exam',
                r'exam\s+\d+\s+results?',
            ],
            'system_stats': [
                r'system\s+(stats|statistics|overview)',
                r'dashboard',
            ],
            'help': [
                r'\b(help|commands?)\b',
                r'what\s+can\s+you',
            ],
        }
    
    def load_entity_patterns(self) -> Dict[str, str]:
        """Load entity extraction patterns"""
        return {
            'exam_id': r'exam\s+#?(\d+)',
            'candidate_name': r'candidate\s+(\w+)',
            'number': r'\b(\d+)\b',
        }
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for NLP"""
        # Convert to lowercase
        text = text.lower().strip()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def get_db_connection(self):
        """Get database connection"""
        return mysql.connector.connect(**self.db_config)
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract entities using regex patterns"""
        entities = {}
        text_lower = text.lower()
        
        for entity_type, pattern in self.entity_patterns.items():
            match = re.search(pattern, text_lower)
            if match:
                entities[entity_type] = match.group(1)
        
        return entities
    
    def detect_intent(self, text: str) -> Optional[str]:
        """Detect user intent from text"""
        text_lower = text.lower()
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    logger.info(f"✅ Matched intent '{intent}' with pattern '{pattern}'")
                    return intent
        
        logger.warning(f"⚠️ No intent matched for: '{text_lower}'")
        return None
    
    def generate_response(self, message: str, context: Dict[str, Any] = None) -> str:
        """Generate intelligent response based on message"""
        try:
            # Preprocess message
            message = self.preprocess_text(message)
            
            # Extract entities
            entities = self.extract_entities(message)
            
            # Detect intent
            intent = self.detect_intent(message)
            
            logger.info(f"💬 Intent: {intent}, Entities: {entities}")
            
            # Route to appropriate handler (all use database)
            if intent == 'greeting':
                return self.handle_greeting()
            elif intent == 'exam_count':
                return self.handle_exam_count()
            elif intent == 'exam_list':
                return self.handle_exam_list()
            elif intent == 'exam_details':
                return self.handle_exam_details(entities)
            elif intent == 'candidate_count':
                return self.handle_candidate_count()
            elif intent == 'candidate_list':
                return self.handle_candidate_list()
            elif intent == 'results':
                return self.handle_results()
            elif intent == 'average_score':
                return self.handle_average_score()
            elif intent == 'top_performers':
                return self.handle_top_performers(entities)
            elif intent == 'pass_rate':
                return self.handle_pass_rate()
            elif intent == 'exam_results':
                return self.handle_exam_results(entities)
            elif intent == 'system_stats':
                return self.handle_system_stats()
            elif intent == 'help':
                return self.handle_help()
            else:
                return self.fallback_response()
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            return f"I encountered an error: {str(e)}"
    
    def handle_greeting(self) -> str:
        """Handle greeting intent"""
        greetings = [
            "Hello! I'm your AI assistant. How can I help you with the exam system today?",
            "Hi there! I can help you with exam statistics, candidate information, and more. What would you like to know?",
            "Greetings! I'm here to assist you. Ask me anything about exams, candidates, or results!"
        ]
        import random
        return random.choice(greetings)
    
    def handle_exam_count(self) -> str:
        """Get total exam count from database"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT COUNT(*) as total FROM exams")
            total = cursor.fetchone()['total']
            
            cursor.execute("""
                SELECT exam_type, COUNT(*) as count 
                FROM exams 
                GROUP BY exam_type
            """)
            breakdown = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            if total == 0:
                return "There are currently no exams in the system."
            
            response = f"📊 **Exam Statistics:**\n\n• **Total Exams:** {total}\n\n**Breakdown by Type:**\n"
            for row in breakdown:
                response += f"• {row['exam_type'].upper()}: {row['count']} exam(s)\n"
            
            return response
        except Exception as e:
            logger.error(f"Error: {e}")
            return f"Error retrieving exam count: {str(e)}"
    
    def handle_exam_list(self) -> str:
        """List all exams from database"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT id, title, exam_type, duration, total_marks, is_published
                FROM exams
                ORDER BY created_at DESC
                LIMIT 10
            """)
            exams = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            if not exams:
                return "No exams found in the system."
            
            response = f"📚 **Exams List** ({len(exams)} exams):\n\n"
            for exam in exams:
                status = "✅ Published" if exam['is_published'] else "📝 Draft"
                response += f"**{exam['title']}** (ID: {exam['id']})\n"
                response += f"• Type: {exam['exam_type'].upper()} | {exam['duration']} mins | {exam['total_marks']} marks\n"
                response += f"• Status: {status}\n\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_exam_details(self, entities: Dict) -> str:
        """Get specific exam details"""
        exam_id = entities.get('exam_id')
        if not exam_id:
            return "Please specify an exam ID. Example: 'details for exam 5'"
        
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT e.*, COUNT(q.id) as question_count
                FROM exams e
                LEFT JOIN questions q ON e.id = q.exam_id
                WHERE e.id = %s
                GROUP BY e.id
            """, (exam_id,))
            exam = cursor.fetchone()
            
            if not exam:
                return f"Exam #{exam_id} not found."
            
            cursor.execute("SELECT COUNT(*) as attempts FROM exam_attempts WHERE exam_id = %s", (exam_id,))
            attempts = cursor.fetchone()['attempts']
            
            cursor.close()
            conn.close()
            
            response = f"📋 **{exam['title']}**\n\n"
            response += f"• ID: {exam['id']} | Type: {exam['exam_type'].upper()}\n"
            response += f"• Duration: {exam['duration']} mins | Marks: {exam['total_marks']}\n"
            response += f"• Questions: {exam['question_count']} | Attempts: {attempts}\n"
            response += f"• Status: {'✅ Published' if exam['is_published'] else '📝 Draft'}\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_candidate_count(self) -> str:
        """Get candidate count from database"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'candidate'")
            total = cursor.fetchone()['total']
            
            cursor.close()
            conn.close()
            
            return f"👥 There are **{total} candidates** registered in the system."
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_candidate_list(self) -> str:
        """List all candidates"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT username, name, email
                FROM users
                WHERE role = 'candidate'
                ORDER BY created_at DESC
                LIMIT 10
            """)
            candidates = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            if not candidates:
                return "No candidates found."
            
            response = f"👥 **Candidates** ({len(candidates)}):\n\n"
            for c in candidates:
                response += f"• **{c['name']}** (@{c['username']}) - {c['email']}\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_results(self) -> str:
        """Get recent exam results"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT ea.candidate_name, ea.score, ea.total_marks, ea.percentage,
                       ea.completed_at, e.title
                FROM exam_attempts ea
                JOIN exams e ON ea.exam_id = e.id
                WHERE ea.status = 'completed'
                ORDER BY ea.completed_at DESC
                LIMIT 10
            """)
            attempts = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            if not attempts:
                return "No exam results available yet."
            
            response = f"📊 **Recent Results** ({len(attempts)}):\n\n"
            for a in attempts:
                icon = "✅" if a['percentage'] >= 35 else "❌"
                response += f"{icon} **{a['candidate_name']}** - {a['title']}\n"
                response += f"   {a['score']}/{a['total_marks']} ({a['percentage']:.1f}%)\n\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_average_score(self) -> str:
        """Calculate average score"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT AVG(percentage) as avg_score, COUNT(*) as total
                FROM exam_attempts
                WHERE status = 'completed'
            """)
            result = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            avg = result['avg_score'] or 0
            total = result['total']
            
            return f"📊 **Average Score:** {avg:.2f}% (based on {total} exams)"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_pass_rate(self) -> str:
        """Calculate pass rate from database"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN percentage >= 35 THEN 1 ELSE 0 END) as passed
                FROM exam_attempts
                WHERE status = 'completed'
            """)
            result = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            total = result['total'] or 0
            passed = result['passed'] or 0
            failed = total - passed
            pass_rate = (passed / total * 100) if total > 0 else 0
            
            response = f"📊 **Pass Rate Statistics:**\n\n"
            response += f"• **Total Exams:** {total}\n"
            response += f"• **Passed:** {passed} ({pass_rate:.1f}%)\n"
            response += f"• **Failed:** {failed} ({100-pass_rate:.1f}%)\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_exam_results(self, entities: Dict) -> str:
        """Get results for specific exam"""
        exam_id = entities.get('exam_id')
        if not exam_id:
            return "Please specify an exam ID. Example: 'results for exam 5'"
        
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT title FROM exams WHERE id = %s", (exam_id,))
            exam = cursor.fetchone()
            
            if not exam:
                return f"Exam #{exam_id} not found."
            
            cursor.execute("""
                SELECT candidate_name, score, total_marks, percentage
                FROM exam_attempts
                WHERE exam_id = %s AND status = 'completed'
                ORDER BY percentage DESC
            """, (exam_id,))
            attempts = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            if not attempts:
                return f"No submissions yet for '{exam['title']}'."
            
            response = f"📊 **Results for '{exam['title']}'** ({len(attempts)} submissions):\n\n"
            for a in attempts:
                icon = "✅" if a['percentage'] >= 35 else "❌"
                response += f"{icon} **{a['candidate_name']}**: {a['score']}/{a['total_marks']} ({a['percentage']:.1f}%)\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_system_stats(self) -> str:
        """Get system overview from database"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT COUNT(*) as total FROM exams")
            exams = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'candidate'")
            candidates = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as total FROM exam_attempts")
            attempts = cursor.fetchone()['total']
            
            cursor.execute("""
                SELECT AVG(percentage) as avg 
                FROM exam_attempts 
                WHERE status = 'completed'
            """)
            avg = cursor.fetchone()['avg'] or 0
            
            cursor.close()
            conn.close()
            
            response = f"📊 **System Overview:**\n\n"
            response += f"• **Total Exams:** {exams}\n"
            response += f"• **Total Candidates:** {candidates}\n"
            response += f"• **Total Attempts:** {attempts}\n"
            response += f"• **Average Score:** {avg:.2f}%\n"
            
            return response
        except Exception as e:
            return f"Error: {str(e)}"
    
    def handle_help(self) -> str:
        """Handle help request"""
        return """
🤖 **I can help you with:**

**Exam Information:**
• "How many exams?"
• "List all exams"
• "Details for exam 5"

**Candidate Information:**
• "How many candidates?"
• "List all candidates"

**Results & Performance:**
• "Show recent results"
• "Average score"
• "Top 5 performers"
• "Pass rate"
• "Results for exam 5"

**System Stats:**
• "System stats"
• "Dashboard overview"

Just ask me anything!
"""
    
    def fallback_response(self) -> str:
        """Fallback response when intent not recognized"""
        return """
I'm not sure I understood. Try asking:

• "How many exams?"
• "Show recent results"
• "Top performers"
• "System stats"
• "Pass rate"

Or type "help" for all commands.
"""

# Initialize global NLP chatbot
try:
    nlp_chatbot = NLPChatbot()
    logger.info("✅ NLP Chatbot initialized successfully")
except Exception as e:
    logger.error(f"❌ Failed to initialize NLP Chatbot: {e}")
    nlp_chatbot = None
