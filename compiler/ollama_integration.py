"""
Ollama integration for AI-powered report generation
"""

import requests
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class OllamaReportGenerator:
    """AI-powered report generator using Ollama with llama3:latest"""
    
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.model = "llama3:latest"
        self.check_ollama_connection()
    
    def check_ollama_connection(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [model['name'] for model in models]
                if self.model in model_names:
                    logger.info(f"Ollama connected successfully with {self.model}")
                    return True
                else:
                    logger.warning(f"Model {self.model} not found. Available models: {model_names}")
                    return False
            else:
                logger.error(f"Ollama API returned status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            return False
    
    def generate_completion(self, prompt: str, max_tokens: int = 2000) -> str:
        """Generate completion using Ollama"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.7,
                    "top_p": 0.9
                }
            }
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "Error generating report with AI"
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Ollama API: {e}")
            return "Error connecting to AI service"
    
    def generate_exam_analysis_report(self, exam_data: Dict[str, Any], 
                                    analytics_data: Dict[str, Any]) -> str:
        """Generate comprehensive exam analysis report"""
        
        prompt = f"""
You are an expert educational analyst. Generate a comprehensive exam analysis report based on the following data:

EXAM DETAILS:
- Title: {exam_data.get('title', 'N/A')}
- Type: {exam_data.get('exam_type', 'N/A')}
- Duration: {exam_data.get('duration', 'N/A')} minutes
- Total Questions: {len(exam_data.get('questions', []))}
- Total Marks: {exam_data.get('total_marks', 'N/A')}

PERFORMANCE STATISTICS:
- Total Attempts: {analytics_data['stats'].get('total_attempts', 0)}
- Average Score: {analytics_data['stats'].get('avg_score', 0):.2f}
- Average Percentage: {analytics_data['stats'].get('avg_percentage', 0):.2f}%
- Highest Score: {analytics_data['stats'].get('max_percentage', 0):.2f}%
- Lowest Score: {analytics_data['stats'].get('min_percentage', 0):.2f}%

QUESTION-WISE ANALYSIS:
"""
        
        for i, q in enumerate(analytics_data['questions_analysis'], 1):
            prompt += f"""
Question {i}: {q.get('question_text', 'N/A')[:100]}...
- Difficulty: {q.get('difficulty', 'N/A')}
- Total Answers: {q.get('total_answers', 0)}
- Correct Answers: {q.get('correct_answers', 0)}
- Accuracy Rate: {q.get('accuracy', 0):.1f}%
- Average Time Taken: {q.get('avg_time_taken', 0):.1f} seconds
"""
        
        prompt += """

Please provide a detailed analysis report including:

1. EXECUTIVE SUMMARY
   - Overall exam performance assessment
   - Key findings and insights

2. PERFORMANCE ANALYSIS
   - Score distribution analysis
   - Comparison with expected performance levels
   - Identification of high and low performing areas

3. QUESTION ANALYSIS
   - Most challenging questions (low accuracy)
   - Easiest questions (high accuracy)
   - Time management patterns
   - Recommendations for question improvements

4. LEARNING INSIGHTS
   - Knowledge gaps identified
   - Areas requiring additional focus
   - Strengths demonstrated by candidates

5. RECOMMENDATIONS
   - For instructors: Teaching improvements
   - For students: Study recommendations
   - For exam design: Question modifications

6. STATISTICAL INSIGHTS
   - Performance trends
   - Difficulty level appropriateness
   - Time allocation effectiveness

Format the report professionally with clear headings and bullet points. Make it actionable and insightful.
"""
        
        return self.generate_completion(prompt, max_tokens=3000)
    
    def generate_candidate_feedback(self, candidate_data: Dict[str, Any], 
                                  exam_data: Dict[str, Any]) -> str:
        """Generate personalized feedback for a candidate"""
        
        prompt = f"""
Generate personalized feedback for an exam candidate based on their performance:

CANDIDATE INFORMATION:
- Name: {candidate_data.get('candidate_name', 'N/A')}
- Score: {candidate_data.get('score', 0)}/{candidate_data.get('total_marks', 0)}
- Percentage: {candidate_data.get('percentage', 0):.2f}%

EXAM DETAILS:
- Title: {exam_data.get('title', 'N/A')}
- Type: {exam_data.get('exam_type', 'N/A')}
- Duration: {exam_data.get('duration', 'N/A')} minutes

Please provide personalized feedback including:

1. PERFORMANCE SUMMARY
   - Overall performance assessment
   - Grade/Level achieved

2. STRENGTHS IDENTIFIED
   - Areas where the candidate performed well
   - Skills demonstrated

3. AREAS FOR IMPROVEMENT
   - Specific topics needing attention
   - Skills to develop further

4. RECOMMENDATIONS
   - Study suggestions
   - Practice areas
   - Resources to explore

5. ENCOURAGEMENT
   - Positive reinforcement
   - Motivation for continued learning

Keep the tone constructive, encouraging, and specific. Make it helpful for the candidate's learning journey.
"""
        
        return self.generate_completion(prompt, max_tokens=1500)
    
    def analyze_cheating_incidents(self, cheating_data: List[Dict[str, Any]]) -> str:
        """Analyze cheating incidents and provide insights"""
        
        if not cheating_data:
            return "No suspicious activities detected during the exam."
        
        prompt = f"""
Analyze the following suspicious activities detected during an online exam:

INCIDENTS DETECTED:
"""
        
        for i, incident in enumerate(cheating_data, 1):
            prompt += f"""
Incident {i}:
- Type: {incident.get('type', 'Unknown')}
- Timestamp: {incident.get('timestamp', 'N/A')}
- Description: {incident.get('description', 'N/A')}
- Severity: {incident.get('severity', 'N/A')}
"""
        
        prompt += """

Please provide:

1. INCIDENT ANALYSIS
   - Summary of detected activities
   - Severity assessment
   - Pattern identification

2. RISK ASSESSMENT
   - Likelihood of actual cheating
   - Impact on exam integrity
   - Confidence level in detection

3. RECOMMENDATIONS
   - Actions to take
   - Follow-up investigations needed
   - Preventive measures for future exams

4. TECHNICAL INSIGHTS
   - Detection system performance
   - Areas for improvement in monitoring

Be objective and professional in your analysis.
"""
        
        return self.generate_completion(prompt, max_tokens=2000)
    
    def generate_question_improvement_suggestions(self, question_data: Dict[str, Any]) -> str:
        """Generate suggestions for improving specific questions"""
        
        prompt = f"""
Analyze this exam question and provide improvement suggestions:

QUESTION DETAILS:
- Text: {question_data.get('question_text', 'N/A')}
- Type: {question_data.get('question_type', 'N/A')}
- Difficulty: {question_data.get('difficulty', 'N/A')}
- Accuracy Rate: {question_data.get('accuracy', 0):.1f}%
- Average Time Taken: {question_data.get('avg_time_taken', 0):.1f} seconds

PERFORMANCE DATA:
- Total Attempts: {question_data.get('total_answers', 0)}
- Correct Answers: {question_data.get('correct_answers', 0)}

Please provide:

1. QUESTION ANALYSIS
   - Clarity assessment
   - Difficulty appropriateness
   - Performance interpretation

2. IMPROVEMENT SUGGESTIONS
   - Wording improvements
   - Structure enhancements
   - Clarity modifications

3. DIFFICULTY ADJUSTMENT
   - Is the difficulty level appropriate?
   - Suggestions for adjustment

4. ALTERNATIVE APPROACHES
   - Different ways to test the same concept
   - Enhanced question formats

Be specific and actionable in your suggestions.
"""
        
        return self.generate_completion(prompt, max_tokens=1500)

# Initialize global Ollama report generator
try:
    ollama_generator = OllamaReportGenerator()
except Exception as e:
    logger.error(f"Failed to initialize Ollama generator: {e}")
    ollama_generator = None
