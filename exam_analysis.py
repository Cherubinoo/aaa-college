"""
Exam Performance Analysis and Reporting Module
Handles Ollama integration and SMTP email reporting
"""

import requests
import smtplib
import json
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Configure logging
logger = logging.getLogger(__name__)

# Configuration for Ollama and SMTP
OLLAMA_BASE_URL = "http://localhost:11434"  # Default Ollama URL
OLLAMA_MODEL = "llama3:latest"  # Using Llama3 latest model

# SMTP Configuration
SMTP_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "delightcherubino@gmail.com",  # Your Gmail address
    "sender_password": "rduh gorf ynvv qsts",  # Replace with your Gmail app password
    "admin_email": "953623243023@ritrjpm.ac.in"  # Receiver email address
}

class ExamAnalyzer:
    """Handles exam performance analysis using Ollama"""
    
    def __init__(self, ollama_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL):
        self.ollama_url = ollama_url
        self.model = model
    
    def analyze_performance(self, exam_data):
        """Use Ollama to analyze exam performance and generate insights"""
        try:
            # Prepare the prompt for Ollama
            prompt = f"""
            Analyze the following exam performance data and provide insights:
            
            Exam Data:
            - Total Problems: {exam_data.get('total_problems', 0)}
            - Completed Problems: {exam_data.get('completed_problems', 0)}
            - Time Taken: {exam_data.get('time_taken', 0)} minutes
            - Warnings: {exam_data.get('warnings', 0)}
            - Snapshots Taken: {exam_data.get('snapshots_taken', 0)}
            - Code Complexity: {exam_data.get('avg_complexity', 'N/A')}
            - Test Results: {exam_data.get('test_results', {})}
            
            Please provide:
            1. Overall performance assessment
            2. Strengths and areas for improvement
            3. Recommendations for future practice
            4. Risk assessment based on behavior patterns
            
            Keep the response concise and professional.
            """
            
            # Call Ollama API
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', 'Analysis unavailable')
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "Performance analysis temporarily unavailable"
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama connection error: {e}")
            return "Performance analysis service unavailable"
        except Exception as e:
            logger.error(f"Ollama analysis error: {e}")
            return "Error in performance analysis"
    
    def test_connection(self):
        """Test Ollama connection and return available models"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                return {
                    'success': True,
                    'message': 'Ollama connection successful',
                    'available_models': [m.get('name', 'Unknown') for m in models]
                }
            else:
                return {'success': False, 'message': 'Ollama connection failed'}
        except Exception as e:
            return {'success': False, 'message': f'Ollama connection error: {str(e)}'}

class EmailReporter:
    """Handles email reporting functionality"""
    
    def __init__(self, smtp_config=SMTP_CONFIG):
        self.smtp_config = smtp_config
    
    def send_performance_report(self, exam_data, analysis, recipient_email=None):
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
            logger.error(f"Failed to send email report: {e}")
            return False
    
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
    def collect_exam_data(session_data=None, snapshots_log='snapshots.log'):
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
            with open(snapshots_log, 'r') as f:
                snapshots = f.readlines()
                exam_data['snapshots_taken'] = len(snapshots)
                exam_data['tab_switches'] = len([s for s in snapshots if 'tab' in s.lower()])
                exam_data['copy_paste_violations'] = len([s for s in snapshots if 'copy_paste' in s.lower()])
        except FileNotFoundError:
            pass
        
        return exam_data
    
    @staticmethod
    def save_report_to_file(exam_data, analysis, email_sent, filename='exam_reports.log'):
        """Save exam report to file"""
        try:
            report_data = {
                'timestamp': datetime.now().isoformat(),
                'exam_data': exam_data,
                'analysis': analysis,
                'email_sent': email_sent
            }
            
            with open(filename, 'a') as f:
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
    """Complete exam analysis workflow"""
    # Collect data
    exam_data = ExamDataCollector.collect_exam_data(session_data)
    
    # Update with frontend data if provided
    if frontend_data:
        exam_data.update(frontend_data)
    
    # Analyze performance
    analyzer = ExamAnalyzer()
    analysis = analyzer.analyze_performance(exam_data)
    
    # Send report
    reporter = EmailReporter()
    email_sent = reporter.send_performance_report(exam_data, analysis)
    
    # Save to file
    ExamDataCollector.save_report_to_file(exam_data, analysis, email_sent)
    
    return {
        'exam_data': exam_data,
        'analysis': analysis,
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
