"""
Test Ollama programming question generation
"""
from compiler.ollama_integration import ollama_generator

print("Testing Ollama programming question generation...")
print("=" * 60)

if not ollama_generator:
    print("ERROR: Ollama generator not initialized!")
    print("Make sure Ollama is running: ollama serve")
    exit(1)

# Test parameters
topic = "Python Lists and Arrays"
difficulty = "medium"
num_questions = 2

print(f"\nGenerating {num_questions} questions on '{topic}' (difficulty: {difficulty})")
print("This will take 30-60 seconds...")
print()

try:
    questions = ollama_generator.generate_programming_exam_questions(
        topic=topic,
        difficulty=difficulty,
        num_questions=num_questions
    )
    
    if not questions:
        print("No questions generated!")
    else:
        print(f"\nSuccessfully generated {len(questions)} questions!")
        print("=" * 60)
        
        for i, q in enumerate(questions, 1):
            print(f"\nQUESTION {i}:")
            print(f"Difficulty: {q.get('difficulty')}")
            print(f"Marks: {q.get('marks')}")
            print(f"Problem: {q.get('question_text')[:200]}...")
            print(f"Function: {q.get('function_signature')}")
            print(f"Test cases: {len(q.get('test_cases', []))}")
            print(f"Time complexity: {q.get('time_complexity')}")
            print("-" * 60)
        
        print("\n SUCCESS! Questions generated successfully!")
        print("\nYou can now use the web interface at:")
        print("http://127.0.0.1:5000/admin/generate_questions")

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
