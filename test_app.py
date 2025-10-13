#!/usr/bin/env python3
"""
Test script for the Python Compiler application
"""

import requests
import json
import time

def test_api():
    """Test the Flask API endpoints"""
    base_url = "http://localhost:5000"
    
    print("Testing Python Compiler API...")
    print("=" * 50)
    
    # Wait a moment for the server to start
    time.sleep(2)
    
    try:
        # Test 1: Get all problems
        print("1. Testing GET /api/problems")
        response = requests.get(f"{base_url}/api/problems")
        if response.status_code == 200:
            problems = response.json()
            print(f"   ✓ Successfully retrieved {len(problems)} problems")
            print(f"   ✓ First problem: {problems['1']['title']}")
        else:
            print(f"   ✗ Failed with status code: {response.status_code}")
        
        # Test 2: Get specific problem
        print("\n2. Testing GET /api/problems/1")
        response = requests.get(f"{base_url}/api/problems/1")
        if response.status_code == 200:
            problem = response.json()
            print(f"   ✓ Successfully retrieved problem: {problem['title']}")
            print(f"   ✓ Test cases: {len(problem['test_cases'])}")
        else:
            print(f"   ✗ Failed with status code: {response.status_code}")
        
        # Test 3: Test code execution
        print("\n3. Testing POST /api/execute")
        test_code = """
def hello_world():
    return "Hello, World!"
"""
        response = requests.post(f"{base_url}/api/execute", 
                               json={"code": test_code, "problem_id": 1})
        if response.status_code == 200:
            result = response.json()
            print(f"   ✓ Code executed successfully")
            print(f"   ✓ Tests passed: {result['passed_tests']}/{result['total_tests']}")
        else:
            print(f"   ✗ Failed with status code: {response.status_code}")
        
        # Test 4: Test simple code run
        print("\n4. Testing POST /api/run")
        simple_code = "print('Hello from Python!')"
        response = requests.post(f"{base_url}/api/run", 
                               json={"code": simple_code})
        if response.status_code == 200:
            result = response.json()
            print(f"   ✓ Code run successfully")
            print(f"   ✓ Output: {result['output'].strip()}")
        else:
            print(f"   ✗ Failed with status code: {response.status_code}")
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("   ✗ Could not connect to the server. Make sure Flask app is running on localhost:5000")
    except Exception as e:
        print(f"   ✗ Error: {e}")

if __name__ == "__main__":
    test_api()
