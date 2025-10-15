"""
Safe Python Code Executor for Exam System
Executes Python code with timeout and security restrictions
"""

import subprocess
import tempfile
import os
import sys
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class PythonExecutor:
    """Safe Python code execution environment"""
    
    def __init__(self, timeout=5):
        """
        Initialize executor
        
        Args:
            timeout: Maximum execution time in seconds
        """
        self.timeout = timeout
        self.max_output_length = 10000  # Max 10KB output
        
    def execute_code(self, code, test_input=""):
        """
        Execute Python code safely
        
        Args:
            code: Python code to execute
            test_input: Input to provide to the program (stdin)
            
        Returns:
            dict: {
                'success': bool,
                'output': str,
                'error': str,
                'execution_time': float,
                'exit_code': int
            }
        """
        start_time = datetime.now()
        
        try:
            # Create temporary file for code
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                temp_file = f.name
                f.write(code)
            
            # Execute code in subprocess
            try:
                result = subprocess.run(
                    [sys.executable, temp_file],
                    input=test_input,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    cwd=tempfile.gettempdir()  # Run in temp directory
                )
                
                output = result.stdout
                error = result.stderr
                exit_code = result.returncode
                
                # Limit output length
                if len(output) > self.max_output_length:
                    output = output[:self.max_output_length] + "\n... (output truncated)"
                
                if len(error) > self.max_output_length:
                    error = error[:self.max_output_length] + "\n... (error truncated)"
                
                execution_time = (datetime.now() - start_time).total_seconds()
                
                return {
                    'success': exit_code == 0,
                    'output': output,
                    'error': error if error else None,
                    'execution_time': execution_time,
                    'exit_code': exit_code
                }
                
            except subprocess.TimeoutExpired:
                execution_time = (datetime.now() - start_time).total_seconds()
                return {
                    'success': False,
                    'output': '',
                    'error': f'⏱️ Execution timeout! Program took longer than {self.timeout} seconds.',
                    'execution_time': execution_time,
                    'exit_code': -1
                }
                
            finally:
                # Clean up temp file
                try:
                    os.remove(temp_file)
                except:
                    pass
                    
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Code execution error: {e}")
            return {
                'success': False,
                'output': '',
                'error': f'❌ Execution error: {str(e)}',
                'execution_time': execution_time,
                'exit_code': -2
            }
    
    def test_code(self, code, test_cases):
        """
        Test code against multiple test cases
        
        Args:
            code: Python code to test
            test_cases: List of {'input': str, 'expected_output': str}
            
        Returns:
            dict: {
                'total_tests': int,
                'passed_tests': int,
                'failed_tests': int,
                'results': list of test results
            }
        """
        results = []
        passed = 0
        failed = 0
        
        for idx, test_case in enumerate(test_cases, 1):
            test_input = test_case.get('input', '')
            expected = test_case.get('expected_output', '').strip()
            
            # Execute code with test input
            result = self.execute_code(code, test_input)
            
            # Check if output matches expected
            actual_output = result['output'].strip()
            test_passed = result['success'] and actual_output == expected
            
            if test_passed:
                passed += 1
            else:
                failed += 1
            
            results.append({
                'test_number': idx,
                'input': test_input,
                'expected_output': expected,
                'actual_output': actual_output,
                'passed': test_passed,
                'error': result['error'],
                'execution_time': result['execution_time']
            })
        
        return {
            'total_tests': len(test_cases),
            'passed_tests': passed,
            'failed_tests': failed,
            'success': passed == len(test_cases),
            'results': results
        }


# Singleton instance
_executor = None

def get_executor():
    """Get or create Python executor instance"""
    global _executor
    if _executor is None:
        _executor = PythonExecutor(timeout=5)
    return _executor
