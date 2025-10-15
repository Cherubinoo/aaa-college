"""
Enhanced email system for sending results to candidates
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class EnhancedEmailReporter:
    """Enhanced email system for exam results and notifications"""
    
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.sender_email = os.getenv('SENDER_EMAIL', 'your-email@gmail.com')
        self.sender_password = os.getenv('SENDER_PASSWORD', 'your-app-password')
        self.sender_name = os.getenv('SENDER_NAME', 'Exam Monitoring System')
    
    def send_exam_result_email(self, candidate_data: Dict[str, Any], 
                              exam_data: Dict[str, Any], 
                              ai_feedback: str = None,
                              attachments: List[str] = None) -> bool:
        """Send exam result email to candidate"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = f"Exam Results: {exam_data.get('title', 'Your Exam')}"
            message["From"] = f"{self.sender_name} <{self.sender_email}>"
            message["To"] = candidate_data.get('candidate_email', '953623243097@ritrjpm.ac.in')
            
            # Create HTML content
            html_content = self._create_result_html(candidate_data, exam_data, ai_feedback)
            
            # Create plain text version
            text_content = self._create_result_text(candidate_data, exam_data, ai_feedback)
            
            # Add parts to message
            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            
            message.attach(part1)
            message.attach(part2)
            
            # Add attachments if provided
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        self._add_attachment(message, file_path)
            
            # Send email
            return self._send_email(message)
            
        except Exception as e:
            logger.error(f"Error sending result email: {e}")
            return False
    
    def send_exam_invitation(self, candidate_email: str, candidate_name: str, 
                           exam_data: Dict[str, Any], exam_link: str) -> bool:
        """Send exam invitation email"""
        try:
            message = MIMEMultipart("alternative")
            message["Subject"] = f"Exam Invitation: {exam_data.get('title', 'Upcoming Exam')}"
            message["From"] = f"{self.sender_name} <{self.sender_email}>"
            message["To"] = candidate_email
            
            html_content = self._create_invitation_html(candidate_name, exam_data, exam_link)
            text_content = self._create_invitation_text(candidate_name, exam_data, exam_link)
            
            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            
            message.attach(part1)
            message.attach(part2)
            
            return self._send_email(message)
            
        except Exception as e:
            logger.error(f"Error sending invitation email: {e}")
            return False
    
    def send_bulk_results(self, results_data: List[Dict[str, Any]], 
                         exam_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Send results to multiple candidates"""
        sent_emails = []
        failed_emails = []
        
        for result in results_data:
            try:
                success = self.send_exam_result_email(result, exam_data)
                if success:
                    sent_emails.append(result.get('candidate_email', '953623243097@ritrjpm.ac.in'))
                else:
                    failed_emails.append(result.get('candidate_email', '953623243097@ritrjpm.ac.in'))
            except Exception as e:
                logger.error(f"Error sending bulk email to {result.get('candidate_email')}: {e}")
                failed_emails.append(result.get('candidate_email', '953623243097@ritrjpm.ac.in'))
        
        return {
            'sent_emails': sent_emails,
            'failed_emails': failed_emails
        }
    
    def _create_result_html(self, candidate_data: Dict[str, Any], 
                           exam_data: Dict[str, Any], ai_feedback: str = None) -> str:
        """Create HTML email content for exam results"""
        
        score = candidate_data.get('score', 0)
        total_marks = candidate_data.get('total_marks', 0)
        percentage = candidate_data.get('percentage', 0)
        candidate_name = candidate_data.get('candidate_name', 'Student')
        exam_title = exam_data.get('title', 'Your Exam')
        
        # Determine grade based on percentage
        if percentage >= 90:
            grade = "A+"
            grade_color = "#28a745"
        elif percentage >= 80:
            grade = "A"
            grade_color = "#28a745"
        elif percentage >= 70:
            grade = "B"
            grade_color = "#ffc107"
        elif percentage >= 60:
            grade = "C"
            grade_color = "#fd7e14"
        else:
            grade = "F"
            grade_color = "#dc3545"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Exam Results</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; }}
                .score-card {{ background: #f8f9fa; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center; }}
                .score-number {{ font-size: 48px; font-weight: bold; color: {grade_color}; }}
                .grade {{ font-size: 24px; font-weight: bold; color: {grade_color}; margin-top: 10px; }}
                .details {{ margin: 20px 0; }}
                .detail-row {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #eee; }}
                .feedback {{ background: #e3f2fd; border-left: 4px solid #2196f3; padding: 15px; margin: 20px 0; }}
                .footer {{ background: #f8f9fa; padding: 20px; text-align: center; color: #666; }}
                .btn {{ display: inline-block; padding: 12px 24px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; text-decoration: none; border-radius: 6px; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎓 Exam Results</h1>
                    <p>Your performance report is ready</p>
                </div>
                
                <div class="content">
                    <h2>Hello {candidate_name},</h2>
                    <p>Your results for <strong>{exam_title}</strong> are now available.</p>
                    
                    <div class="score-card">
                        <div class="score-number">{percentage:.1f}%</div>
                        <div class="grade">Grade: {grade}</div>
                        <p style="margin-top: 15px; color: #666;">
                            You scored {score} out of {total_marks} marks
                        </p>
                    </div>
                    
                    <div class="details">
                        <h3>Exam Details</h3>
                        <div class="detail-row">
                            <span><strong>Exam:</strong></span>
                            <span>{exam_title}</span>
                        </div>
                        <div class="detail-row">
                            <span><strong>Date:</strong></span>
                            <span>{datetime.now().strftime('%B %d, %Y')}</span>
                        </div>
                        <div class="detail-row">
                            <span><strong>Duration:</strong></span>
                            <span>{exam_data.get('duration', 'N/A')} minutes</span>
                        </div>
                        <div class="detail-row">
                            <span><strong>Type:</strong></span>
                            <span>{exam_data.get('exam_type', 'N/A').upper()}</span>
                        </div>
                    </div>
        """
        
        if ai_feedback:
            html += f"""
                    <div class="feedback">
                        <h3>📝 Personalized Feedback</h3>
                        <div style="white-space: pre-line;">{ai_feedback}</div>
                    </div>
            """
        
        html += f"""
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="#" class="btn">View Detailed Report</a>
                    </div>
                    
                    <p style="color: #666; font-size: 14px;">
                        This is an automated message from the Exam Monitoring System. 
                        If you have any questions, please contact your instructor.
                    </p>
                </div>
                
                <div class="footer">
                    <p>&copy; 2025 Exam Monitoring System. All rights reserved.</p>
                    <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _create_result_text(self, candidate_data: Dict[str, Any], 
                           exam_data: Dict[str, Any], ai_feedback: str = None) -> str:
        """Create plain text email content for exam results"""
        
        score = candidate_data.get('score', 0)
        total_marks = candidate_data.get('total_marks', 0)
        percentage = candidate_data.get('percentage', 0)
        candidate_name = candidate_data.get('candidate_name', 'Student')
        exam_title = exam_data.get('title', 'Your Exam')
        
        text = f"""
EXAM RESULTS
============

Hello {candidate_name},

Your results for "{exam_title}" are now available.

SCORE: {score}/{total_marks} ({percentage:.1f}%)

EXAM DETAILS:
- Exam: {exam_title}
- Date: {datetime.now().strftime('%B %d, %Y')}
- Duration: {exam_data.get('duration', 'N/A')} minutes
- Type: {exam_data.get('exam_type', 'N/A').upper()}
"""
        
        if ai_feedback:
            text += f"""

PERSONALIZED FEEDBACK:
{ai_feedback}
"""
        
        text += f"""

This is an automated message from the Exam Monitoring System.
If you have any questions, please contact your instructor.

Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
© 2025 Exam Monitoring System. All rights reserved.
        """
        
        return text
    
    def _create_invitation_html(self, candidate_name: str, exam_data: Dict[str, Any], exam_link: str) -> str:
        """Create HTML invitation email"""
        exam_title = exam_data.get('title', 'Upcoming Exam')
        exam_date = exam_data.get('exam_date', 'TBD')
        duration = exam_data.get('duration', 'N/A')
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                .content {{ padding: 30px; }}
                .btn {{ display: inline-block; padding: 12px 24px; background: #28a745; color: white; text-decoration: none; border-radius: 6px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📋 Exam Invitation</h1>
                </div>
                <div class="content">
                    <h2>Hello {candidate_name},</h2>
                    <p>You have been invited to take the following exam:</p>
                    <h3>{exam_title}</h3>
                    <p><strong>Date:</strong> {exam_date}</p>
                    <p><strong>Duration:</strong> {duration} minutes</p>
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{exam_link}" class="btn">Start Exam</a>
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
    
    def _create_invitation_text(self, candidate_name: str, exam_data: Dict[str, Any], exam_link: str) -> str:
        """Create plain text invitation email"""
        return f"""
EXAM INVITATION

Hello {candidate_name},

You have been invited to take the following exam:

{exam_data.get('title', 'Upcoming Exam')}

Date: {exam_data.get('exam_date', 'TBD')}
Duration: {exam_data.get('duration', 'N/A')} minutes

Exam Link: {exam_link}

Please click the link above to start your exam.
        """
    
    def _add_attachment(self, message: MIMEMultipart, file_path: str):
        """Add file attachment to email"""
        try:
            with open(file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {os.path.basename(file_path)}'
            )
            message.attach(part)
        except Exception as e:
            logger.error(f"Error adding attachment {file_path}: {e}")
    
    def _send_email(self, message: MIMEMultipart) -> bool:
        """Send email using SMTP"""
        try:
            # Create secure connection and send email
            context = ssl.create_default_context()
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
            
            logger.info(f"Email sent successfully to {message['To']}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False
    
    def test_email_connection(self) -> Dict[str, Any]:
        """Test email configuration"""
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.sender_email, self.sender_password)
            
            return {
                'success': True,
                'message': 'Email configuration is working correctly'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Email configuration error: {str(e)}'
            }

# Initialize global enhanced email reporter
enhanced_email_reporter = EnhancedEmailReporter()
