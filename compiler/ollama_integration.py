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
    
    def generate_completion(self, prompt: str, max_tokens: int = 2000, timeout: int = 120) -> str:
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
            
            logger.info(f"Sending request to Ollama (timeout: {timeout}s)...")
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '').strip()
                logger.info(f"Ollama generation completed successfully ({len(generated_text)} chars)")
                return generated_text
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "Error generating report with AI"
                
        except requests.exceptions.Timeout:
            logger.error(f"Ollama request timed out after {timeout} seconds")
            return "TIMEOUT: AI service took too long to respond. Try a simpler request or check if Ollama is running properly."
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama service")
            return "CONNECTION_ERROR: Cannot connect to Ollama. Please ensure Ollama is running (ollama serve)."
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Ollama API: {e}")
            return f"REQUEST_ERROR: {str(e)}"
    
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
- Average Score: {analytics_data['stats'].get('avg_score', 0) or 0:.2f}
- Average Percentage: {analytics_data['stats'].get('avg_percentage', 0) or 0:.2f}%
- Highest Score: {analytics_data['stats'].get('max_percentage', 0) or 0:.2f}%
- Lowest Score: {analytics_data['stats'].get('min_percentage', 0) or 0:.2f}%

QUESTION-WISE ANALYSIS:
"""
        
        for i, q in enumerate(analytics_data['questions_analysis'], 1):
            prompt += f"""
Question {i}: {q.get('question_text', 'N/A')[:100]}...
- Difficulty: {q.get('difficulty', 'N/A')}
- Total Answers: {q.get('total_answers', 0)}
- Correct Answers: {q.get('correct_answers', 0)}
- Accuracy Rate: {q.get('accuracy', 0) or 0:.1f}%
- Average Time Taken: {q.get('avg_time_taken', 0) or 0:.1f} seconds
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
        
        return self.generate_completion(prompt, max_tokens=3000, timeout=300)
    
    def generate_candidate_feedback(self, candidate_data: Dict[str, Any], 
                                  exam_data: Dict[str, Any]) -> str:
        """Generate personalized feedback for a candidate"""
        
        prompt = f"""
Generate personalized feedback for an exam candidate based on their performance:

CANDIDATE INFORMATION:
- Name: {candidate_data.get('candidate_name', 'N/A')}
- Score: {candidate_data.get('score', 0)}/{candidate_data.get('total_marks', 0)}
- Percentage: {candidate_data.get('percentage', 0) or 0:.2f}%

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
    
    def generate_programming_exam_questions(self, topic: str, difficulty: str, num_questions: int = 5) -> List[Dict[str, Any]]:
        """Generate programming exam questions with test cases based on user input"""
        
        prompt = f"""
You are an expert programming instructor. Generate {num_questions} programming questions for an exam.

REQUIREMENTS:
- Topic: {topic}
- Difficulty: {difficulty}
- Include complete problem statement
- Provide input/output examples
- Include test cases with expected outputs
- Make questions progressively challenging

For each question, provide in this EXACT JSON format:
{
    "question_text": "problem description here",
    "difficulty": "{difficulty}",
    "marks": <number between 5-20>,
    "function_signature": "def function_name(parameters):",
    "test_cases": [
        {"input": "value", "expected_output": "result", "explanation": "why"},
        {"input": "value", "expected_output": "result", "explanation": "why"},
        {"input": "value", "expected_output": "result", "explanation": "why"}
    ],
    "hints": ["hint1", "hint2"],
    "time_complexity": "expected complexity"
}

Generate {num_questions} complete programming questions as a JSON array. Respond ONLY with valid JSON, no other text.
"""
        
        try:
            response = self.generate_completion(prompt, max_tokens=4000, timeout=180)
            
            # Try to parse JSON from response
            # Sometimes Ollama adds extra text, so we need to extract JSON
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                questions = json.loads(json_str)
                logger.info(f"Generated {len(questions)} programming questions")
                return questions
            else:
                logger.error("No JSON array found in response")
                return self._generate_fallback_questions(topic, difficulty, num_questions)
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            logger.error(f"Response was: {response[:500]}")
            return self._generate_fallback_questions(topic, difficulty, num_questions)
        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            return self._generate_fallback_questions(topic, difficulty, num_questions)
    
    def _generate_fallback_questions(self, topic: str, difficulty: str, num_questions: int) -> List[Dict[str, Any]]:
        """Generate basic fallback questions if Ollama fails"""
        return [
            {
                "question_text": f"Write a Python function to solve a {difficulty} level problem related to {topic}. "
                                f"The function should take appropriate inputs and return the expected output. "
                                f"Include proper error handling and edge cases.",
                "difficulty": difficulty,
                "marks": 10,
                "function_signature": "def solve_problem(input_data):",
                "test_cases": [
                    {"input": "test_input_1", "expected_output": "expected_1", "explanation": "Basic test case"},
                    {"input": "test_input_2", "expected_output": "expected_2", "explanation": "Edge case"},
                    {"input": "test_input_3", "expected_output": "expected_3", "explanation": "Complex case"}
                ],
                "hints": [
                    f"Consider using appropriate data structures for {topic}",
                    "Handle edge cases carefully",
                    "Optimize for time complexity"
                ],
                "time_complexity": "O(n)"
            }
            for i in range(num_questions)
        ]
    
    def generate_programming_test_cases(self, code: str, function_name: str) -> List[Dict[str, Any]]:
        """Generate test cases for programming problems"""
        
        prompt = f"""
Generate comprehensive test cases for the following programming problem:

PROBLEM DESCRIPTION:
{code}

FUNCTION NAME: {function_name}
DIFFICULTY LEVEL: {difficulty}

Please generate 5-7 test cases that cover:
1. Basic functionality (normal cases)
2. Edge cases (empty inputs, single elements, etc.)
3. Boundary conditions (min/max values)
4. Special cases (negative numbers, special characters, etc.)

For each test case, provide:
- Input parameters (as they would be passed to the function)
- Expected output
- Brief description of what the test case validates

Format your response as a JSON array with this structure:
[
  {{
    "input": "(parameter1, parameter2, ...)",
    "expected": "expected_output",
    "description": "what this test validates"
  }}
]

IMPORTANT: Return ONLY the JSON array, no additional text or explanation.
"""
        
        # Increase timeout for generation tasks
        response = self.generate_completion(prompt, max_tokens=1500, timeout=180)
        
        # Check for error responses
        if response.startswith(('TIMEOUT:', 'CONNECTION_ERROR:', 'REQUEST_ERROR:')):
            logger.error(f"Test case generation failed: {response}")
            return []
        
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                test_cases = json.loads(json_match.group())
                logger.info(f"Successfully generated {len(test_cases)} test cases")
                return test_cases
            else:
                logger.error(f"Could not extract JSON from Ollama response. Response: {response[:200]}")
                return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test cases JSON: {e}. Response: {response[:200]}")
            return []
    
    def generate_mcq_questions(self, topic: str, difficulty: str, count: int = 5) -> List[Dict[str, Any]]:
        """Generate MCQ questions for a given topic"""
        
        prompt = f"""
Generate {count} multiple choice questions (MCQ) on the topic: {topic}
Difficulty level: {difficulty}

For each question, provide:
- Question text
- 4 options (A, B, C, D)
- Correct answer (letter)
- Brief explanation

Format your response as a JSON array with this structure:
[
  {{
    "question": "question text",
    "options": ["option A", "option B", "option C", "option D"],
    "correct_answer": "A",
    "explanation": "why this is correct"
  }}
]

IMPORTANT: Return ONLY the JSON array, no additional text.
"""
        
        # Increase timeout for generation tasks
        response = self.generate_completion(prompt, max_tokens=2000, timeout=180)
        
        # Check for error responses
        if response.startswith(('TIMEOUT:', 'CONNECTION_ERROR:', 'REQUEST_ERROR:')):
            logger.error(f"MCQ Generation failed: {response}")
            return []
        
        try:
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                questions = json.loads(json_match.group())
                logger.info(f"Successfully generated {len(questions)} MCQ questions")
                return questions
            else:
                logger.error(f"Could not extract JSON from Ollama response. Response: {response[:200]}")
                return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse MCQ JSON: {e}. Response: {response[:200]}")
            return []
    
    def generate_reasoning_questions(self, topic: str, difficulty: str, count: int = 5) -> List[Dict[str, Any]]:
        """Generate reasoning questions for a given topic"""
        
        prompt = f"""
Generate {count} reasoning/analytical questions on the topic: {topic}
Difficulty level: {difficulty}

These should be logical reasoning, pattern recognition, or analytical thinking questions.

For each question, provide:
- Question text (can include patterns, sequences, or logical scenarios)
- Correct answer
- Brief explanation of the reasoning

Format your response as a JSON array with this structure:
[
  {{
    "question": "question text with scenario/pattern",
    "correct_answer": "the answer",
    "explanation": "reasoning behind the answer"
  }}
]

IMPORTANT: Return ONLY the JSON array, no additional text.
"""
        
        # Increase timeout for generation tasks
        response = self.generate_completion(prompt, max_tokens=2000, timeout=180)
        
        # Check for error responses
        if response.startswith(('TIMEOUT:', 'CONNECTION_ERROR:', 'REQUEST_ERROR:')):
            logger.error(f"Reasoning Generation failed: {response}")
            return []
        
        try:
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                questions = json.loads(json_match.group())
                logger.info(f"Successfully generated {len(questions)} reasoning questions")
                return questions
            else:
                logger.error(f"Could not extract JSON from Ollama response. Response: {response[:200]}")
                return []
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse reasoning questions JSON: {e}. Response: {response[:200]}")
            return []
    
    def answer_admin_question(self, question: str, context: Dict[str, Any] = None) -> str:
        """Answer admin questions about exam data"""
        
        context_str = ""
        if context:
            context_str = f"\n\nCONTEXT DATA:\n{json.dumps(context, indent=2)}"
        
        prompt = f"""
You are an AI assistant helping an exam administrator. Answer the following question based on the provided context:

QUESTION: {question}{context_str}

Provide a clear, concise, and helpful answer. If you need to reference specific data from the context, do so explicitly. If the context doesn't contain enough information to answer fully, state what additional information would be needed.
"""
        
        return self.generate_completion(prompt, max_tokens=1000)

# Initialize global Ollama report generator
try:
    ollama_generator = OllamaReportGenerator()
except Exception as e:
    logger.error(f"Failed to initialize Ollama generator: {e}")
    ollama_generator = None
