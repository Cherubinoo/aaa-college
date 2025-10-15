"""
PDF generation utilities for exam results and reports
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import logging
from typing import Dict, Any, List
from pathlib import Path

logger = logging.getLogger(__name__)

class ExamPDFGenerator:
    """Generate PDF reports for exam results"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#283593'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            spaceAfter=8,
            alignment=TA_LEFT
        ))
    
    def generate_candidate_result_pdf(self, output_path: str, candidate_data: Dict[str, Any], 
                                     exam_data: Dict[str, Any], answers_data: List[Dict[str, Any]] = None) -> bool:
        """Generate PDF report for candidate exam result"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=A4,
                                   rightMargin=72, leftMargin=72,
                                   topMargin=72, bottomMargin=18)
            
            story = []
            
            # Title
            title = Paragraph(f"Exam Result Report", self.styles['CustomTitle'])
            story.append(title)
            story.append(Spacer(1, 0.3*inch))
            
            # Exam Information
            story.append(Paragraph("Exam Information", self.styles['CustomHeading']))
            exam_info_data = [
                ['Exam Title:', exam_data.get('title', 'N/A')],
                ['Exam Type:', exam_data.get('exam_type', 'N/A').upper()],
                ['Duration:', f"{exam_data.get('duration', 'N/A')} minutes"],
                ['Total Marks:', str(exam_data.get('total_marks', 'N/A'))],
                ['Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            ]
            
            exam_table = Table(exam_info_data, colWidths=[2*inch, 4*inch])
            exam_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(exam_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Candidate Information
            story.append(Paragraph("Candidate Information", self.styles['CustomHeading']))
            candidate_info_data = [
                ['Name:', candidate_data.get('candidate_name', 'N/A')],
                ['Username:', candidate_data.get('candidate_username', 'N/A')],
                ['Email:', candidate_data.get('candidate_email', 'N/A')],
                ['Start Time:', candidate_data.get('start_time', 'N/A')],
                ['End Time:', candidate_data.get('end_time', 'N/A')]
            ]
            
            candidate_table = Table(candidate_info_data, colWidths=[2*inch, 4*inch])
            candidate_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(candidate_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Results
            story.append(Paragraph("Exam Results", self.styles['CustomHeading']))
            
            score = candidate_data.get('score', 0)
            total_marks = candidate_data.get('total_marks', 0)
            percentage = candidate_data.get('percentage', 0)
            
            # Determine grade
            if percentage >= 90:
                grade = 'A+'
                grade_color = colors.HexColor('#4caf50')
            elif percentage >= 80:
                grade = 'A'
                grade_color = colors.HexColor('#8bc34a')
            elif percentage >= 70:
                grade = 'B'
                grade_color = colors.HexColor('#ffc107')
            elif percentage >= 60:
                grade = 'C'
                grade_color = colors.HexColor('#ff9800')
            elif percentage >= 50:
                grade = 'D'
                grade_color = colors.HexColor('#ff5722')
            else:
                grade = 'F'
                grade_color = colors.HexColor('#f44336')
            
            results_data = [
                ['Score:', f"{score} / {total_marks}"],
                ['Percentage:', f"{percentage:.2f}%"],
                ['Grade:', grade],
                ['Status:', 'PASSED' if percentage >= 50 else 'FAILED']
            ]
            
            results_table = Table(results_data, colWidths=[2*inch, 4*inch])
            results_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#fff3e0')),
                ('BACKGROUND', (1, 2), (1, 2), grade_color),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('TEXTCOLOR', (1, 2), (1, 2), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 2), (1, 3), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(results_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Cheating incidents if any
            cheating_incidents = candidate_data.get('cheating_incidents')
            if cheating_incidents:
                import json
                if isinstance(cheating_incidents, str):
                    cheating_incidents = json.loads(cheating_incidents)
                
                if cheating_incidents and len(cheating_incidents) > 0:
                    story.append(Paragraph("⚠️ Suspicious Activities Detected", self.styles['CustomHeading']))
                    
                    for incident in cheating_incidents[:5]:  # Show max 5 incidents
                        incident_text = f"• {incident.get('type', 'Unknown')}: {incident.get('description', 'N/A')}"
                        story.append(Paragraph(incident_text, self.styles['CustomBody']))
                    
                    story.append(Spacer(1, 0.2*inch))
            
            # Footer
            story.append(Spacer(1, 0.5*inch))
            footer_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(footer_text, self.styles['CustomBody']))
            
            # Build PDF
            doc.build(story)
            logger.info(f"Generated PDF report: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            return False
    
    def generate_exam_analytics_pdf(self, output_path: str, exam_data: Dict[str, Any], 
                                   analytics_data: Dict[str, Any]) -> bool:
        """Generate PDF report for exam analytics"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=A4,
                                   rightMargin=72, leftMargin=72,
                                   topMargin=72, bottomMargin=18)
            
            story = []
            
            # Title
            title = Paragraph(f"Exam Analytics Report", self.styles['CustomTitle'])
            story.append(title)
            story.append(Spacer(1, 0.3*inch))
            
            # Exam Information
            story.append(Paragraph(f"Exam: {exam_data.get('title', 'N/A')}", self.styles['CustomHeading']))
            
            stats = analytics_data.get('stats', {})
            
            # Statistics Table
            stats_data = [
                ['Metric', 'Value'],
                ['Total Attempts', str(stats.get('total_attempts', 0))],
                ['Average Score', f"{stats.get('avg_score', 0):.2f}"],
                ['Average Percentage', f"{stats.get('avg_percentage', 0):.2f}%"],
                ['Highest Score', f"{stats.get('max_percentage', 0):.2f}%"],
                ['Lowest Score', f"{stats.get('min_percentage', 0):.2f}%"]
            ]
            
            stats_table = Table(stats_data, colWidths=[3*inch, 3*inch])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(stats_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Question Analysis
            story.append(Paragraph("Question-wise Performance", self.styles['CustomHeading']))
            
            questions_analysis = analytics_data.get('questions_analysis', [])
            if questions_analysis:
                q_data = [['Q#', 'Difficulty', 'Accuracy', 'Avg Time']]
                
                for i, q in enumerate(questions_analysis[:10], 1):  # Show max 10 questions
                    q_data.append([
                        str(i),
                        q.get('difficulty', 'N/A'),
                        f"{q.get('accuracy', 0):.1f}%",
                        f"{q.get('avg_time_taken', 0):.1f}s"
                    ])
                
                q_table = Table(q_data, colWidths=[0.75*inch, 1.5*inch, 1.5*inch, 1.5*inch])
                q_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#283593')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                story.append(q_table)
            
            # Build PDF
            doc.build(story)
            logger.info(f"Generated analytics PDF: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating analytics PDF: {e}")
            return False

    def generate_ai_report_pdf(self, output_path: str, exam_title: str, report_content: str) -> bool:
        """Generate PDF for AI-generated exam report"""
        try:
            doc = SimpleDocTemplate(output_path, pagesize=A4,
                                   rightMargin=72, leftMargin=72,
                                   topMargin=72, bottomMargin=18)
            
            story = []
            
            # Title
            title = Paragraph(f"AI-Generated Exam Analysis", self.styles['CustomTitle'])
            story.append(title)
            story.append(Spacer(1, 0.2*inch))
            
            # Exam Title
            exam_para = Paragraph(f"<b>Exam:</b> {exam_title}", self.styles['CustomHeading'])
            story.append(exam_para)
            story.append(Spacer(1, 0.2*inch))
            
            # Report Content
            # Split by lines and create paragraphs
            for line in report_content.split('\n'):
                if line.strip():
                    # Handle headings (lines with numbers or special formatting)
                    if line.strip().startswith(('1.', '2.', '3.', '4.', '5.', '6.', '#')):
                        para = Paragraph(f"<b>{line}</b>", self.styles['CustomHeading'])
                    else:
                        para = Paragraph(line, self.styles['CustomBody'])
                    story.append(para)
                else:
                    story.append(Spacer(1, 0.1*inch))
            
            # Footer
            story.append(Spacer(1, 0.5*inch))
            footer_text = f"Generated by AI on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(footer_text, self.styles['CustomBody']))
            
            # Build PDF
            doc.build(story)
            logger.info(f"Generated AI report PDF: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating AI report PDF: {e}")
            return False

# Initialize global PDF generator
pdf_generator = ExamPDFGenerator()
