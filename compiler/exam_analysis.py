"""
Exam Performance Analysis and Reporting Module
Handles Ollama integration and SMTP email reporting
"""

import requests
import smtplib
import json
import logging
import os
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from pathlib import Path

# Video analysis now handled by Google Face Mesh detector
# See face_mesh_detector.py for head movement analysis

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

# Configuration for Ollama and SMTP from environment variables
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:latest")

# SMTP Configuration from environment variables
SMTP_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "sender_email": os.getenv("SENDER_EMAIL", ""),
    "sender_password": os.getenv("SENDER_PASSWORD", ""),
    "admin_email": os.getenv("ADMIN_EMAIL", "")
}

# Validate email configuration
if not all([SMTP_CONFIG["sender_email"], SMTP_CONFIG["sender_password"], SMTP_CONFIG["admin_email"]]):
    logger.warning("Email configuration incomplete. Email reporting may not work. Check .env file.")

class ExamAnalyzer:
    """Handles exam performance analysis using Ollama"""
    
    def __init__(self):
        # Use the working OllamaReportGenerator
        # Try multiple import strategies for ollama_generator
        self.ollama_generator = None
        self.ollama_available = False
        
        # Strategy 1: Relative import
        try:
            from .ollama_integration import ollama_generator
            self.ollama_generator = ollama_generator
            self.ollama_available = ollama_generator is not None
            logger.info("Successfully imported ollama_generator (relative import)")
        except ImportError:
            pass
        
        # Strategy 2: Direct import from same directory
        if not self.ollama_available:
            try:
                import sys
                import os
                current_dir = os.path.dirname(__file__)
                if current_dir not in sys.path:
                    sys.path.insert(0, current_dir)
                from ollama_integration import ollama_generator
                self.ollama_generator = ollama_generator
                self.ollama_available = ollama_generator is not None
                logger.info("Successfully imported ollama_generator (direct import)")
            except ImportError:
                pass
        
        # Strategy 3: Import from compiler module
        if not self.ollama_available:
            try:
                from compiler.ollama_integration import ollama_generator
                self.ollama_generator = ollama_generator
                self.ollama_available = ollama_generator is not None
                logger.info("Successfully imported ollama_generator (compiler module)")
            except ImportError:
                pass
        
        if not self.ollama_available:
            logger.error("Could not import ollama_generator with any strategy")
            self.ollama_generator = None
    
    def analyze_performance(self, exam_data):
        """Use Ollama to analyze exam performance and generate insights"""
        if not self.ollama_available or not self.ollama_generator:
            return "AI analysis service not available - Ollama not configured"
        
        try:
            # Prepare the prompt for analysis
            prompt = f"""
Analyze the following exam performance data and provide professional insights:

EXAM PERFORMANCE DATA:
- Total Problems: {exam_data.get('total_problems', 0)}
- Completed Problems: {exam_data.get('completed_problems', 0)}
- Completion Rate: {(exam_data.get('completed_problems', 0) / max(exam_data.get('total_problems', 1), 1)) * 100:.1f}%
- Time Taken: {exam_data.get('time_taken', 0)} minutes
- Warnings Issued: {exam_data.get('warnings', 0)}
- Snapshots Captured: {exam_data.get('snapshots_taken', 0)}
- Code Complexity: {exam_data.get('avg_complexity', 'N/A')}
- Test Results: {exam_data.get('test_results', {})}
- Tab Switches: {exam_data.get('tab_switches', 0)}
- Copy/Paste Violations: {exam_data.get('copy_paste_violations', 0)}

BEHAVIORAL ANALYSIS:
- Refresh Attempts: {exam_data.get('refresh_attempts', 0)}
- Suspicious Activities: {exam_data.get('suspicious_activities', 0)}

Please provide a comprehensive analysis including:

1. PERFORMANCE ASSESSMENT
   - Overall performance evaluation
   - Completion rate analysis
   - Time management assessment

2. BEHAVIORAL PATTERNS
   - Analysis of monitoring data
   - Risk assessment based on behavior
   - Academic integrity evaluation

3. STRENGTHS IDENTIFIED
   - Areas of good performance
   - Positive behavioral indicators

4. AREAS FOR IMPROVEMENT
   - Skills needing development
   - Time management suggestions
   - Study recommendations

5. RECOMMENDATIONS
   - Specific action items for improvement
   - Future exam preparation advice
   - Learning resources suggestions

Keep the response professional, constructive, and actionable. Format with clear sections and bullet points.
"""
            
            # Use the working Ollama generator
            analysis = self.ollama_generator.generate_completion(prompt, max_tokens=1500)
            
            if analysis and "Error" not in analysis:
                return analysis
            else:
                return "AI analysis completed but response was unclear - please review exam data manually"
                
        except Exception as e:
            logger.error(f"Ollama analysis error: {e}")
            return f"AI analysis encountered an error: {str(e)}"
    
    def test_connection(self):
        """Test Ollama connection using the generator"""
        if not self.ollama_available or not self.ollama_generator:
            return {'success': False, 'message': 'Ollama generator not available'}
        
        try:
            # Test the connection using the generator
            connection_ok = self.ollama_generator.check_ollama_connection()
            if connection_ok:
                return {
                    'success': True,
                    'message': 'Ollama connection successful via generator',
                    'model': self.ollama_generator.model
                }
            else:
                return {'success': False, 'message': 'Ollama generator connection failed'}
        except Exception as e:
            return {'success': False, 'message': f'Ollama connection error: {str(e)}'}

class EmailReporter:
    """Handles email reporting functionality"""
    
    def __init__(self, smtp_config=SMTP_CONFIG):
        self.smtp_config = smtp_config
    
    def send_performance_report(self, exam_data, analysis, face_mesh_analysis=None, recipient_email=None):
        """Send performance report via email"""
        try:
            if not recipient_email:
                recipient_email = self.smtp_config["admin_email"]
                
            # Create email content
            msg = MIMEMultipart()
            msg['From'] = self.smtp_config["sender_email"]
            msg['To'] = recipient_email
            msg['Subject'] = f"Exam Performance Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            
            # Email body
            body = f"""
            EXAM PERFORMANCE REPORT
            ======================
            
            Candidate: {exam_data.get('candidate_id', 'Unknown')}
            Exam Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            PERFORMANCE SUMMARY:
            - Total Problems: {exam_data.get('total_problems', 0)}
            - Completed Problems: {exam_data.get('completed_problems', 0)}
            - Completion Rate: {(exam_data.get('completed_problems', 0) / max(exam_data.get('total_problems', 1), 1)) * 100:.1f}%
            - Time Taken: {exam_data.get('time_taken', 0)} minutes
            - Warnings Issued: {exam_data.get('warnings', 0)}
            - Snapshots Captured: {exam_data.get('snapshots_taken', 0)}
            - Average Code Complexity: {exam_data.get('avg_complexity', 'N/A')}
            
            DETAILED ANALYSIS:
            {analysis}
            
            BEHAVIORAL PATTERNS:
            - Tab Switches: {exam_data.get('tab_switches', 0)}
            - Copy/Paste Violations: {exam_data.get('copy_paste_violations', 0)}
            - Refresh Attempts: {exam_data.get('refresh_attempts', 0)}
            
            FACE MESH ANALYSIS:
            {self._format_face_mesh_analysis(face_mesh_analysis or {})}
            
            This report was generated automatically by the exam monitoring system.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(self.smtp_config["smtp_server"], self.smtp_config["smtp_port"])
            server.starttls()
            server.login(self.smtp_config["sender_email"], self.smtp_config["sender_password"])
            text = msg.as_string()
            server.sendmail(self.smtp_config["sender_email"], recipient_email, text)
            server.quit()
            
            logger.info(f"Performance report sent to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def _format_face_mesh_analysis(self, face_mesh_data):
        """Format Face Mesh analysis for email report"""
        if not face_mesh_data:
            return "- Face Mesh analysis not available or failed"
        
        # Handle the new format from our updated analysis
        analysis_summary = face_mesh_data.get('analysis_summary', 'No analysis available')
        total_detections = face_mesh_data.get('total_detections', 0)
        suspicious_events = face_mesh_data.get('suspicious_events', 0)
        event_breakdown = face_mesh_data.get('event_breakdown', {})
        
        formatted = f"""- Analysis Summary: {analysis_summary}
            - Total Detections: {total_detections}
            - Suspicious Events: {suspicious_events}"""
        
        if event_breakdown:
            formatted += "\n            - Event Breakdown:"
            for event, count in event_breakdown.items():
                event_name = event.replace('_', ' ').title()
                formatted += f"\n              • {event_name}: {count}"
        
        return formatted
    
    def test_email_config(self):
        """Test email configuration with a sample report"""
        try:
            test_data = {
                'candidate_id': 'test_user',
                'total_problems': 10,
                'completed_problems': 8,
                'time_taken': 15,
                'warnings': 1,
                'snapshots_taken': 3
            }
            
            test_analysis = "This is a test analysis generated for email configuration testing."
            email_sent = self.send_performance_report(test_data, test_analysis)
            
            return {
                'success': email_sent,
                'message': 'Test email sent successfully' if email_sent else 'Failed to send test email'
            }
            
        except Exception as e:
            return {'success': False, 'message': str(e)}

class ExamDataCollector:
    """Collects and processes exam data for analysis"""
    
    @staticmethod
    def collect_exam_data(session_data=None, snapshots_log=None):
        """Collect comprehensive exam data for analysis"""
        exam_data = {
            'candidate_id': session_data.get('role', 'unknown') if session_data else 'unknown',
            'total_problems': 10,  # Default number of problems
            'completed_problems': 0,  # Will be updated from frontend
            'time_taken': 15,  # Default time
            'warnings': 0,  # Will be updated from frontend
            'snapshots_taken': 0,  # Will be updated from frontend
            'tab_switches': 0,
            'copy_paste_violations': 0,
            'refresh_attempts': 0,
            'test_results': {},
            'avg_complexity': 'O(1)'
        }
        
        # Read snapshots log to count violations
        try:
            if snapshots_log is None:
                # Use relative path from this file
                snapshots_log = str(Path(__file__).parent / 'snapshots.log')
            
            with open(snapshots_log, 'r', encoding='utf-8') as f:
                snapshots = f.readlines()
                exam_data['snapshots_taken'] = len(snapshots)
                exam_data['tab_switches'] = len([s for s in snapshots if 'tab' in s.lower()])
                exam_data['copy_paste_violations'] = len([s for s in snapshots if 'copy_paste' in s.lower()])
        except FileNotFoundError:
            logger.warning(f"Snapshots log not found: {snapshots_log}")
        except Exception as e:
            logger.error(f"Error reading snapshots log: {e}")
        
        return exam_data
    
    @staticmethod
    def save_report_to_file(exam_data, analysis, email_sent, filename=None):
        """Save exam report to file"""
        try:
            if filename is None:
                # Use path relative to project root
                base_path = Path(__file__).parent.parent
                filename = str(base_path / 'exam_reports.log')
            
            report_data = {
                'timestamp': datetime.now().isoformat(),
                'exam_data': exam_data,
                'analysis': analysis,
                'email_sent': email_sent
            }
            
            with open(filename, 'a', encoding='utf-8') as f:
                f.write(f"{datetime.now()}: {json.dumps(report_data)}\n")
            
            return True
        except Exception as e:
            logger.error(f"Failed to save report to file: {e}")
            return False

# Convenience functions for easy integration
def analyze_exam_performance(exam_data):
    """Convenience function to analyze exam performance"""
    analyzer = ExamAnalyzer()
    return analyzer.analyze_performance(exam_data)

def send_exam_report(exam_data, analysis, recipient_email=None):
    """Convenience function to send exam report"""
    reporter = EmailReporter()
    return reporter.send_performance_report(exam_data, analysis, recipient_email)

def collect_and_analyze_exam(session_data=None, frontend_data=None):
    """Complete exam analysis workflow with Google Face Mesh analysis"""
    # Collect data
    exam_data = ExamDataCollector.collect_exam_data(session_data)
    
    # Add frontend data if provided
    if frontend_data:
        exam_data.update(frontend_data)
    
    # Collect Face Mesh analysis data
    face_mesh_analysis = None
    face_mesh_detector = None
    
    # Try multiple import strategies for face_mesh_detector
    try:
        from .face_mesh_detector import face_mesh_detector
    except ImportError:
        try:
            from face_mesh_detector import face_mesh_detector
        except ImportError:
            try:
                from compiler.face_mesh_detector import face_mesh_detector
            except ImportError:
                logger.warning("Could not import face_mesh_detector")
                face_mesh_detector = None
    
    try:
        if face_mesh_detector and hasattr(face_mesh_detector, 'get_analysis_summary'):
            face_mesh_summary = face_mesh_detector.get_analysis_summary()
            if face_mesh_summary and face_mesh_summary.get('suspicious_events', 0) > 0:
                face_mesh_analysis = {
                    'total_detections': face_mesh_summary.get('total_analyses', 0),
                    'suspicious_events': face_mesh_summary.get('suspicious_events', 0),
                    'event_breakdown': face_mesh_summary.get('event_breakdown', {}),
                    'analysis_summary': 'Head movement monitoring active - extreme turns detected' if face_mesh_summary.get('suspicious_events', 0) > 0 else 'Head movement monitoring active - no violations detected'
                }
            else:
                face_mesh_analysis = {
                    'analysis_summary': 'Face Mesh monitoring completed - no suspicious head movements detected',
                    'total_detections': face_mesh_summary.get('total_analyses', 0) if face_mesh_summary else 0,
                    'suspicious_events': 0
                }
        else:
            face_mesh_analysis = {'analysis_summary': 'Face Mesh analysis not available - detector not active'}
    except Exception as e:
        logger.error(f"Error collecting Face Mesh data: {e}")
        face_mesh_analysis = {'analysis_summary': 'Face Mesh analysis failed - system error'}
    
    # Analyze performance with AI
    analyzer = ExamAnalyzer()
    analysis = analyzer.analyze_performance(exam_data)
    
    # Send report
    reporter = EmailReporter()
    email_sent = reporter.send_performance_report(exam_data, analysis, face_mesh_analysis)
    
    logger.info("Exam analysis and reporting completed")
    
    return {
        'exam_data': exam_data,
        'analysis': analysis,
        'face_mesh_analysis': face_mesh_analysis,
        'email_sent': email_sent
    }

if __name__ == "__main__":
    # Test the modules
    print("Testing Exam Analysis Module...")
    
    # Test Ollama connection
    analyzer = ExamAnalyzer()
    ollama_test = analyzer.test_connection()
    print(f"Ollama Test: {ollama_test}")
    
    # Test email configuration
    reporter = EmailReporter()
    email_test = reporter.test_email_config()
    print(f"Email Test: {email_test}")
    
    # Test complete workflow
    test_data = {
        'completed_problems': 8,
        'warnings': 2,
        'test_results': {'passed': 6, 'failed': 2},
        'avg_complexity': 'O(n)'
    }
    
    result = collect_and_analyze_exam(frontend_data=test_data)
    print(f"Complete Analysis Result: {result['email_sent']}")
