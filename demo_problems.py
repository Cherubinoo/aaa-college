#!/usr/bin/env python3
"""
Demo script showing all 10 Python problems and their solutions
"""

def hello_world():
    """Problem 1: Hello World"""
    return "Hello, World!"

def add_numbers(a, b):
    """Problem 2: Add Two Numbers"""
    return a + b

def find_maximum(numbers):
    """Problem 3: Find Maximum"""
    if not numbers:
        return None
    max_val = numbers[0]
    for num in numbers:
        if num > max_val:
            max_val = num
    return max_val

def even_or_odd(number):
    """Problem 4: Check Even or Odd"""
    return "even" if number % 2 == 0 else "odd"

def count_vowels(text):
    """Problem 5: Count Vowels"""
    vowels = "aeiouAEIOU"
    count = 0
    for char in text:
        if char in vowels:
            count += 1
    return count

def reverse_string(text):
    """Problem 6: Reverse String"""
    return text[::-1]

def factorial(n):
    """Problem 7: Factorial"""
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def is_prime(n):
    """Problem 8: Check Prime"""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

def sum_list(numbers):
    """Problem 9: Sum of List"""
    total = 0
    for num in numbers:
        total += num
    return total

def find_length(text):
    """Problem 10: Find Length (without len())"""
    count = 0
    for char in text:
        count += 1
    return count

def run_tests():
    """Run all test cases for demonstration"""
    print("Python Compiler - Problem Solutions Demo")
    print("=" * 60)
    
    # Test cases for each problem
    test_cases = [
        # Problem 1: Hello World
        {
            "name": "Hello World",
            "function": hello_world,
            "tests": [("()", "Hello, World!")]
        },
        # Problem 2: Add Two Numbers
        {
            "name": "Add Two Numbers",
            "function": add_numbers,
            "tests": [("(5, 3)", 8), ("(-2, 7)", 5), ("(0, 0)", 0)]
        },
        # Problem 3: Find Maximum
        {
            "name": "Find Maximum",
            "function": find_maximum,
            "tests": [("([1, 5, 3, 9, 2])", 9), ("([-1, -5, -3])", -1), ("([42])", 42)]
        },
        # Problem 4: Even or Odd
        {
            "name": "Check Even or Odd",
            "function": even_or_odd,
            "tests": [("(4)", "even"), ("(7)", "odd"), ("(0)", "even")]
        },
        # Problem 5: Count Vowels
        {
            "name": "Count Vowels",
            "function": count_vowels,
            "tests": [("('hello')", 2), ("('python')", 1), ("('xyz')", 0)]
        },
        # Problem 6: Reverse String
        {
            "name": "Reverse String",
            "function": reverse_string,
            "tests": [("('hello')", "olleh"), ("('python')", "nohtyp"), ("('a')", "a")]
        },
        # Problem 7: Factorial
        {
            "name": "Factorial",
            "function": factorial,
            "tests": [("(5)", 120), ("(3)", 6), ("(0)", 1)]
        },
        # Problem 8: Check Prime
        {
            "name": "Check Prime",
            "function": is_prime,
            "tests": [("(7)", True), ("(4)", False), ("(2)", True)]
        },
        # Problem 9: Sum of List
        {
            "name": "Sum of List",
            "function": sum_list,
            "tests": [("([1, 2, 3, 4])", 10), ("([-1, -2, 3])", 0), ("([])", 0)]
        },
        # Problem 10: Find Length
        {
            "name": "Find Length",
            "function": find_length,
            "tests": [("('hello')", 5), ("('python programming')", 18), ("('')", 0)]
        }
    ]
    
    total_tests = 0
    passed_tests = 0
    
    for i, problem in enumerate(test_cases, 1):
        print(f"\n{i}. {problem['name']}")
        print("-" * 40)
        
        for j, (input_str, expected) in enumerate(problem['tests'], 1):
            try:
                # Evaluate the function call
                actual = eval(f"problem['function']{input_str}")
                passed = actual == expected
                
                status = "PASS" if passed else "FAIL"
                print(f"   Test {j}: {status}")
                print(f"   Input: {problem['function'].__name__}{input_str}")
                print(f"   Expected: {expected}")
                print(f"   Got: {actual}")
                
                total_tests += 1
                if passed:
                    passed_tests += 1
                    
            except Exception as e:
                print(f"   Test {j}: ERROR - {e}")
                total_tests += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed_tests}/{total_tests} tests passed")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    print("=" * 60)
    print("Ready to use the web interface!")
    print("   Run: python start_app.py")
    print("   Then open: http://localhost:5000")

if __name__ == "__main__":
    run_tests()
