print("""
========================================
AI-POWERED PROGRAMMING QUESTION GENERATOR
========================================

FEATURE ADDED: Automatic programming question generation using Ollama AI

WHAT IT DOES:
=============
- Generates programming exam questions automatically
- Creates test cases with inputs/outputs
- Provides problem descriptions
- Includes hints and time complexity
- Based on user-specified topic and difficulty

HOW TO USE:
===========

METHOD 1: Web Interface (Recommended)
--------------------------------------
1. Start Flask: python app.py
2. Login as admin
3. Go to: http://127.0.0.1:5000/admin/generate_questions
4. Enter:
   - Topic (e.g., "Arrays", "Recursion", "Dynamic Programming")
   - Difficulty (easy/medium/hard)
   - Number of questions (1-10)
5. Click "Generate Questions"
6. Wait 30-60 seconds for AI to generate
7. View generated questions with test cases
8. Copy or save questions for your exam

METHOD 2: API Call
------------------
POST /api/admin/generate_programming_questions
Body:
{
    "topic": "Python Arrays",
    "difficulty": "medium",
    "num_questions": 5
}

Response:
{
    "success": true,
    "questions": [
        {
            "question_text": "problem description",
            "difficulty": "medium",
            "marks": 10,
            "function_signature": "def solve(arr):",
            "test_cases": "[...]",
            "hints": "[...]",
            "time_complexity": "O(n)"
        }
    ]
}

METHOD 3: Python Test Script
-----------------------------
python test_ollama_questions.py

FEATURES:
=========
- AI-generated problem statements
- Automatic test case creation
- Multiple difficulty levels
- Topic-specific questions
- Hints for students
- Time complexity expectations
- Function signatures provided

TOPICS YOU CAN USE:
===================
- Arrays and Lists
- Strings and Text Processing
- Recursion
- Dynamic Programming
- Trees and Graphs
- Sorting and Searching
- Hash Tables and Dictionaries
- Stack and Queue
- Linked Lists
- Greedy Algorithms
- Backtracking
- Bit Manipulation
- Any Python programming concept!

EXAMPLE USAGE:
==============
Topic: "Binary Search Trees"
Difficulty: "medium"
Questions: 3

AI will generate 3 complete programming problems about BST with:
- Problem description
- Function to implement
- 3-5 test cases per question
- Hints
- Expected time complexity

REQUIREMENTS:
=============
1. Ollama must be running: ollama serve
2. llama3 model installed: ollama pull llama3
3. Internet connection (for first-time model download)

TROUBLESHOOTING:
================
If questions don't generate:
1. Check Ollama is running: ollama list
2. Verify llama3 model exists
3. Check terminal for error messages
4. Try with fewer questions (1-2 first)
5. Simplify the topic name

WHAT YOU GET:
=============
Each generated question includes:
- Clear problem statement
- Function signature to implement
- Multiple test cases with:
  * Input values
  * Expected output
  * Explanation
- Hints for solving
- Expected time/space complexity
- Difficulty level
- Marks allocation

BENEFITS:
=========
1. Save time creating exam questions
2. Consistent quality and format
3. Automatically generated test cases
4. Progressive difficulty
5. Topic-focused questions
6. No manual test case writing needed

INTEGRATION:
============
Questions can be:
- Copied manually to exam
- Saved for later use
- Modified as needed
- Used directly in programming exams

========================================
STATUS: FEATURE READY TO USE
========================================

Access the generator at:
http://127.0.0.1:5000/admin/generate_questions

Or test with:
python test_ollama_questions.py
""")
