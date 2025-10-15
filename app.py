from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import subprocess
import sys
import os
import tempfile
import json
from datetime import datetime
import logging
import ast
import threading
import time
from pathlib import Path
from dotenv import load_dotenv
from contextlib import contextmanager

# Load environment variables
load_dotenv()

# Import from compiler folder
from compiler.exam_analysis import ExamAnalyzer, EmailReporter, ExamDataCollector, collect_and_analyze_exam
from compiler.video_processing import initialize_video_monitoring, stop_video_monitoring, get_video_status
from compiler.audio_processing import initialize_audio_monitoring, stop_audio_monitoring, get_audio_status
from compiler.video_processing import video_processor
from compiler.audio_processing import audio_processor
from compiler.advanced_audio_analyzer import advanced_audio_analyzer
try:
    from compiler.face_mesh_detector import face_mesh_detector
    FACE_MESH_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Face Mesh detector not available: {e}")
    face_mesh_detector = None
    FACE_MESH_AVAILABLE = False
from compiler.exam_models import exam_manager
from compiler.ollama_integration import ollama_generator

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Get the directory where this script is located
basedir = Path(__file__).parent.absolute()

# Configure Flask app with correct paths
app = Flask(__name__, 
           template_folder=str(basedir / 'compiler' / 'templates'),
           static_folder=str(basedir / 'static'))
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24).hex())

# Predefined credentials for demonstration
CREDENTIALS = {
    "admin": {"username": "admin", "password": "admin123", "role": "admin"},
    "developer": {"username": "dev", "password": "dev123", "role": "developer"},
    "candidate1": {"username": "candidate1", "password": "cand123", "role": "candidate", "email": "953623243097@ritrjpm.ac.in", "name": "Candidate One"},
    "candidate2": {"username": "candidate2", "password": "cand123", "role": "candidate", "email": "953623243097@ritrjpm.ac.in", "name": "Candidate Two"},
    "candidate3": {"username": "candidate3", "password": "cand123", "role": "candidate", "email": "953623243097@ritrjpm.ac.in", "name": "Candidate Three"}
}

# Initialize exam analysis components
exam_analyzer = ExamAnalyzer()
email_reporter = EmailReporter()

# Global variables for monitoring with thread safety
video_monitoring_active = False
audio_monitoring_active = False
current_session_id = None
monitoring_lock = threading.Lock()  # Thread lock for monitoring state

# Python problems with test cases
PROBLEMS = {
    1: {
        "title": "Hello World",
        "description": "Write a function that returns the string 'Hello, World!'",
        "function_name": "hello_world",
        "test_cases": [
            {"input": "()", "expected": "Hello, World!", "description": "Basic hello world test"},
            {"input": "()", "expected": "Hello, World!", "description": "Function call test"},
            {"input": "()", "expected": "Hello, World!", "description": "Return value test"}
        ],
        "starter_code": "def hello_world():\n    # Write your code here\n    pass"
    },
    2: {
        "title": "Add Two Numbers",
        "description": "Write a function that takes two numbers as parameters and returns their sum",
        "function_name": "add_numbers",
        "test_cases": [
            {"input": "(5, 3)", "expected": 8, "description": "Positive numbers"},
            {"input": "(-2, 7)", "expected": 5, "description": "Negative and positive"},
            {"input": "(0, 0)", "expected": 0, "description": "Zero values"}
        ],
        "starter_code": "def add_numbers(a, b):\n    # Write your code here\n    pass"
    },
    3: {
        "title": "Find Maximum",
        "description": "Write a function that takes a list of numbers and returns the maximum value",
        "function_name": "find_maximum",
        "test_cases": [
            {"input": "([1, 5, 3, 9, 2])", "expected": 9, "description": "List with multiple numbers"},
            {"input": "([-1, -5, -3])", "expected": -1, "description": "List with negative numbers"},
            {"input": "([42])", "expected": 42, "description": "Single element list"}
        ],
        "starter_code": "def find_maximum(numbers):\n    # Write your code here\n    pass"
    },
    4: {
        "title": "Check Even or Odd",
        "description": "Write a function that takes a number and returns 'even' if it's even, 'odd' if it's odd",
        "function_name": "even_or_odd",
        "test_cases": [
            {"input": "(4)", "expected": "even", "description": "Even number"},
            {"input": "(7)", "expected": "odd", "description": "Odd number"},
            {"input": "(0)", "expected": "even", "description": "Zero is even"}
        ],
        "starter_code": "def even_or_odd(number):\n    # Write your code here\n    pass"
    },
    5: {
        "title": "Count Vowels",
        "description": "Write a function that takes a string and returns the count of vowels (a, e, i, o, u)",
        "function_name": "count_vowels",
        "test_cases": [
            {"input": "('hello')", "expected": 2, "description": "String with vowels"},
            {"input": "('python')", "expected": 1, "description": "String with one vowel"},
            {"input": "('xyz')", "expected": 0, "description": "String with no vowels"}
        ],
        "starter_code": "def count_vowels(text):\n    # Write your code here\n    pass"
    },
    6: {
        "title": "Reverse String",
        "description": "Write a function that takes a string and returns the reversed version",
        "function_name": "reverse_string",
        "test_cases": [
            {"input": "('hello')", "expected": "olleh", "description": "Normal string"},
            {"input": "('python')", "expected": "nohtyp", "description": "Programming language"},
            {"input": "('a')", "expected": "a", "description": "Single character"}
        ],
        "starter_code": "def reverse_string(text):\n    # Write your code here\n    pass"
    },
    7: {
        "title": "Factorial",
        "description": "Write a function that calculates the factorial of a number (n!)",
        "function_name": "factorial",
        "test_cases": [
            {"input": "(5)", "expected": 120, "description": "Factorial of 5"},
            {"input": "(3)", "expected": 6, "description": "Factorial of 3"},
            {"input": "(0)", "expected": 1, "description": "Factorial of 0"}
        ],
        "starter_code": "def factorial(n):\n    # Write your code here\n    pass"
    },
    8: {
        "title": "Check Prime",
        "description": "Write a function that checks if a number is prime and returns True or False",
        "function_name": "is_prime",
        "test_cases": [
            {"input": "(7)", "expected": True, "description": "Prime number"},
            {"input": "(4)", "expected": False, "description": "Non-prime number"},
            {"input": "(2)", "expected": True, "description": "Smallest prime"}
        ],
        "starter_code": "def is_prime(n):\n    # Write your code here\n    pass"
    },
    9: {
        "title": "Sum of List",
        "description": "Write a function that takes a list of numbers and returns their sum",
        "function_name": "sum_list",
        "test_cases": [
            {"input": "([1, 2, 3, 4])", "expected": 10, "description": "Positive numbers"},
            {"input": "([-1, -2, 3])", "expected": 0, "description": "Mixed positive and negative"},
            {"input": "([])", "expected": 0, "description": "Empty list"}
        ],
        "starter_code": "def sum_list(numbers):\n    # Write your code here\n    pass"
    },
    10: {
        "title": "Find Length",
        "description": "Write a function that takes a string and returns its length (without using len())",
        "function_name": "find_length",
        "test_cases": [
            {"input": "('hello')", "expected": 5, "description": "Normal string"},
            {"input": "('python programming')", "expected": 18, "description": "Longer string"},
            {"input": "('')", "expected": 0, "description": "Empty string"}
        ],
        "starter_code": "def find_length(text):\n    # Write your code here\n    pass"
    }
}

def analyze_code(code: str) -> dict:
    """Lightweight static analysis to estimate time/space complexity and basic metrics."""
    analysis = {
        'estimated_time_complexity': 'O(1)',
        'estimated_space_complexity': 'O(1)',
        'lines_of_code': 0,
        'max_loop_nesting': 0,
        'recursion_detected': False,
        'num_functions': 0,
        'num_comprehensions': 0,
        'num_list_dict_set_creations': 0,
        'imports': 0,
        'notes': []
    }
    try:
        analysis['lines_of_code'] = len([ln for ln in code.split('\n') if ln.strip() and not ln.strip().startswith('#')])
        tree = ast.parse(code)

        function_names = set()

        class LoopDepthVisitor(ast.NodeVisitor):
            def __init__(self):
                self.current = 0
                self.max_depth = 0
            def generic_visit(self, node):
                super().generic_visit(node)
            def visit_For(self, node):
                self.current += 1
                self.max_depth = max(self.max_depth, self.current)
                self.generic_visit(node)
                self.current -= 1
            def visit_While(self, node):
                self.current += 1
                self.max_depth = max(self.max_depth, self.current)
                self.generic_visit(node)
                self.current -= 1

        class MetricsVisitor(ast.NodeVisitor):
            def __init__(self):
                self.num_functions = 0
                self.num_comprehensions = 0
                self.num_creations = 0
                self.imports = 0
                self.calls = []
            def visit_FunctionDef(self, node):
                self.num_functions += 1
                function_names.add(node.name)
                self.generic_visit(node)
            def visit_AsyncFunctionDef(self, node):
                self.num_functions += 1
                function_names.add(node.name)
                self.generic_visit(node)
            def visit_ListComp(self, node):
                self.num_comprehensions += 1
                self.generic_visit(node)
            def visit_SetComp(self, node):
                self.num_comprehensions += 1
                self.generic_visit(node)
            def visit_DictComp(self, node):
                self.num_comprehensions += 1
                self.generic_visit(node)
            def visit_GeneratorExp(self, node):
                self.num_comprehensions += 1
                self.generic_visit(node)
            def visit_List(self, node):
                self.num_creations += 1
                self.generic_visit(node)
            def visit_Dict(self, node):
                self.num_creations += 1
                self.generic_visit(node)
            def visit_Set(self, node):
                self.num_creations += 1
                self.generic_visit(node)
            def visit_Call(self, node):
                try:
                    if isinstance(node.func, ast.Name):
                        self.calls.append(node.func.id)
                    elif isinstance(node.func, ast.Attribute):
                        self.calls.append(node.func.attr)
                except Exception:
                    pass
                self.generic_visit(node)
            def visit_Import(self, node):
                self.imports += 1
            def visit_ImportFrom(self, node):
                self.imports += 1

        loop_visitor = LoopDepthVisitor()
        loop_visitor.visit(tree)

        metrics_visitor = MetricsVisitor()
        metrics_visitor.visit(tree)

        recursion = any(fname in metrics_visitor.calls for fname in function_names)

        analysis['max_loop_nesting'] = loop_visitor.max_depth
        analysis['num_functions'] = metrics_visitor.num_functions
        analysis['num_comprehensions'] = metrics_visitor.num_comprehensions
        analysis['num_list_dict_set_creations'] = metrics_visitor.num_creations
        analysis['imports'] = metrics_visitor.imports
        analysis['recursion_detected'] = recursion

        # Heuristic Big-O estimation
        depth = loop_visitor.max_depth
        if recursion:
            analysis['estimated_time_complexity'] = 'O(n)' if depth == 0 else f"O(n * n^{depth})"
            analysis['notes'].append('Recursion detected; assuming linear recursion.')
        else:
            if depth <= 0:
                analysis['estimated_time_complexity'] = 'O(n)' if analysis['num_comprehensions'] > 0 else 'O(1)'
            elif depth == 1:
                analysis['estimated_time_complexity'] = 'O(n)'
            elif depth == 2:
                analysis['estimated_time_complexity'] = 'O(n^2)'
            else:
                analysis['estimated_time_complexity'] = f"O(n^{depth})"

        # Space complexity heuristic
        creations = analysis['num_list_dict_set_creations'] + analysis['num_comprehensions']
        analysis['estimated_space_complexity'] = 'O(1)' if creations == 0 else 'O(n)'

    except Exception as e:
        analysis['notes'].append(f'Analysis error: {e}')
    return analysis

@contextmanager
def create_temp_file(code, suffix='.py'):
    """Context manager for temporary file creation and cleanup"""
    temp_file = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix=suffix, delete=False, encoding='utf-8') as f:
            f.write(code)
            temp_file = f.name
        yield temp_file
    finally:
        if temp_file and os.path.exists(temp_file):
            try:
                os.unlink(temp_file)
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file {temp_file}: {e}")

def execute_python_code(code, timeout=5):
    """Execute Python code safely with timeout"""
    try:
        # Basic security checks
        if not code or len(code) > 50000:  # Max 50KB code
            return {
                'success': False,
                'output': '',
                'error': 'Invalid code: empty or too large'
            }
        
        # Execute code using context manager for automatic cleanup
        with create_temp_file(code) as temp_file:
            result = subprocess.run(
                [sys.executable, temp_file],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tempfile.gettempdir()  # Run in temp directory for isolation
            )
            
            return {
                'success': result.returncode == 0,
                'output': result.stdout,
                'error': result.stderr
            }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'output': '',
            'error': 'Code execution timed out'
        }
    except Exception as e:
        logger.error(f"Code execution error: {e}")
        return {
            'success': False,
            'output': '',
            'error': f'Execution error: {str(e)}'
        }

def sanitize_function_name(name):
    """Validate and sanitize function name to prevent injection"""
    import re
    if not name or not isinstance(name, str):
        raise ValueError("Invalid function name")
    # Only allow valid Python identifiers
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', name):
        raise ValueError(f"Invalid function name: {name}")
    return name

def test_function(code, function_name, test_cases):
    """Test a function with given test cases (with injection protection)"""
    results = []
    
    try:
        # Sanitize function name to prevent code injection
        function_name = sanitize_function_name(function_name)
    except ValueError as e:
        logger.error(f"Function name validation failed: {e}")
        return [{
            'test': i,
            'passed': False,
            'description': test_case['description'],
            'expected': test_case['expected'],
            'output': f"Security error: Invalid function name"
        } for i, test_case in enumerate(test_cases)]
    
    # Create test code with proper escaping
    test_code = code + "\n\n"
    test_code += "# Test cases\n"
    test_code += "import json\n"
    test_code += "test_results = []\n"
    
    for i, test_case in enumerate(test_cases):
        # Use json.dumps for safe serialization
        expected_json = json.dumps(test_case['expected'])
        input_str = test_case['input']
        
        test_code += f"try:\n"
        test_code += f"    result = {function_name}{input_str}\n"
        test_code += f"    expected = json.loads({repr(expected_json)})\n"
        test_code += f"    test_results.append({{'test': {i}, 'passed': result == expected, 'expected': expected, 'actual': result, 'error': None}})\n"
        test_code += f"except Exception as e:\n"
        test_code += f"    expected = json.loads({repr(expected_json)})\n"
        test_code += f"    test_results.append({{'test': {i}, 'passed': False, 'expected': expected, 'actual': None, 'error': str(e)}})\n"
    
    test_code += "for result in test_results:\n"
    test_code += "    print(f'Test {result[\"test\"]}: {\"PASS\" if result[\"passed\"] else \"FAIL\"} - Expected: {result[\"expected\"]}, Got: {result[\"actual\"]}')"
    
    # Execute test code
    execution_result = execute_python_code(test_code)
    
    if execution_result['success']:
        # Parse test results from output
        lines = execution_result['output'].strip().split('\n') if execution_result['output'] else []
        for line in lines:
            if 'Test' in line and ':' in line:
                try:
                    parts = line.split(':')
                    if len(parts) >= 2:
                        test_num = int(parts[0].split()[1])
                        status = parts[1].strip().split()[0]
                        if 0 <= test_num < len(test_cases):
                            results.append({
                                'test': test_num,
                                'passed': status == 'PASS',
                                'description': test_cases[test_num]['description'],
                                'expected': test_cases[test_num]['expected'],
                                'output': line
                            })
                except (ValueError, IndexError) as e:
                    logger.warning(f"Failed to parse test result line: {line}, error: {e}")
    else:
        # If execution failed, create failed results
        for i, test_case in enumerate(test_cases):
            results.append({
                'test': i,
                'passed': False,
                'description': test_case['description'],
                'expected': test_case['expected'],
                'output': f"Execution error: {execution_result['error']}"
            })
    
    return results

def start_monitoring(session_id: str):
    """Start video and audio monitoring for exam session (thread-safe)"""
    global video_monitoring_active, audio_monitoring_active, current_session_id
    
    with monitoring_lock:
        try:
            current_session_id = session_id
            
            logger.info("🚀 STARTING EXAM MONITORING SYSTEM")
            logger.info("=" * 60)
            
            # Start main 5-minute video recording
            if initialize_video_monitoring(session_id):
                video_monitoring_active = True
                logger.info(f"📹 MAIN VIDEO RECORDING started for session: {session_id}")
                logger.info("🎬 Recording continuous video for exam duration")
            else:
                logger.warning(f"❌ Failed to start main video recording for session: {session_id}")
            
            # Start continuous audio recording throughout exam
            if initialize_audio_monitoring(session_id):
                audio_monitoring_active = True
                logger.info(f"🎙️ MAIN AUDIO RECORDING started for session: {session_id} (CONTINUOUS)")
                logger.info("🎵 Recording continuous audio throughout entire exam")
            else:
                logger.warning(f"❌ Failed to start main audio recording for session: {session_id}")
            
            # Start advanced audio analysis for SEPARATE suspicious activity detection
            try:
                advanced_audio_analyzer.start_analysis()
                logger.info(f"🔍 AUDIO SUSPICIOUS ACTIVITY MONITORING started for session: {session_id}")
                logger.info("⚡ Will capture SEPARATE 10-second clips when suspicious audio detected")
                logger.info("🎯 Audio monitoring for: Multiple voices, background noise, excessive volume")
            except Exception as e:
                logger.warning(f"❌ Failed to start audio suspicious activity monitoring: {e}")
            
            # Start Google Face Mesh detection for head movement monitoring
            if FACE_MESH_AVAILABLE and face_mesh_detector:
                try:
                    face_mesh_detector.start_analysis()
                    logger.info(f"👤 FACE MESH DETECTION started for session: {session_id}")
                    logger.info("🔄 Will capture SEPARATE 10-second clips when extreme head turns detected")
                    logger.info("🎯 Face monitoring for: Extreme left/right head turns (±25°)")
                except Exception as e:
                    logger.warning(f"❌ Failed to start face mesh detection: {e}")
            else:
                logger.warning("❌ Face Mesh detection not available - MediaPipe not installed")
            
            logger.info("=" * 60)
            logger.info("✅ TRIPLE MONITORING SYSTEM ACTIVE:")
            logger.info("   📹 Main Recording: Continuous video + continuous audio")
            logger.info("   🎙️ Audio Suspicious: 10-sec clips for audio violations")
            logger.info("   👤 Face Mesh: 10-sec clips for extreme head turns")
            logger.info("=" * 60)
                
        except Exception as e:
            logger.error(f"Error starting monitoring: {e}")

def stop_monitoring():
    """Stop video and audio monitoring (thread-safe)"""
    global video_monitoring_active, audio_monitoring_active, current_session_id
    
    with monitoring_lock:
        try:
            logger.info("🛑 STOPPING EXAM MONITORING SYSTEM")
            logger.info("=" * 60)
            
            video_file = None
            audio_file = None
            
            # Stop main video recording
            if video_monitoring_active:
                video_file = stop_video_monitoring()
                video_monitoring_active = False
                logger.info("📹 MAIN VIDEO RECORDING stopped")
                if video_file:
                    logger.info(f"🎬 Main video saved: {video_file}")
            
            # Stop main audio recording
            if audio_monitoring_active:
                audio_file = stop_audio_monitoring(current_session_id)
                audio_monitoring_active = False
                logger.info("🎙️ MAIN AUDIO RECORDING stopped (5-minute session)")
                if audio_file:
                    logger.info(f"🎵 Main audio saved: {audio_file}")
            
            # Stop audio suspicious activity monitoring
            try:
                audio_events_count = len(advanced_audio_analyzer.suspicious_events)
                advanced_audio_analyzer.stop_analysis()
                logger.info("🔍 AUDIO SUSPICIOUS ACTIVITY MONITORING stopped")
                logger.info(f"⚡ Total audio suspicious events detected: {audio_events_count}")
            except Exception as e:
                logger.warning(f"❌ Error stopping audio suspicious activity monitoring: {e}")
            
            # Stop face mesh detection
            face_events_count = 0
            if FACE_MESH_AVAILABLE and face_mesh_detector:
                try:
                    face_events_count = len(face_mesh_detector.suspicious_events)
                    face_mesh_detector.stop_analysis()
                    logger.info("👤 FACE MESH DETECTION stopped")
                    logger.info(f"🔄 Total head turn events detected: {face_events_count}")
                except Exception as e:
                    logger.warning(f"❌ Error stopping face mesh detection: {e}")
            else:
                logger.info("👤 Face Mesh detection was not active")
            
            total_suspicious_events = (audio_events_count if 'audio_events_count' in locals() else 0) + \
                                    (face_events_count if 'face_events_count' in locals() else 0)
            
            if total_suspicious_events > 0:
                logger.info("🚨 Check compiler/suspicious_audio/ and suspicious_video/ for evidence")
            
            logger.info("=" * 60)
            logger.info("✅ EXAM MONITORING COMPLETED:")
            logger.info(f"   📹 Main video: {'✅ Saved' if video_file else '❌ Failed'}")
            logger.info(f"   🎙️ Main audio: {'✅ Saved' if audio_file else '❌ Failed'}")
            logger.info(f"   🔊 Audio violations: {audio_events_count if 'audio_events_count' in locals() else 0} detected")
            logger.info(f"   🔄 Head turn violations: {face_events_count if 'face_events_count' in locals() else 0} detected")
            logger.info(f"   🚨 Total suspicious clips: {total_suspicious_events if 'total_suspicious_events' in locals() else 0}")
            logger.info("=" * 60)
            
            current_session_id = None
            
            return {
                'video_file': video_file,
                'audio_file': audio_file
            }
            
        except Exception as e:
            logger.error(f"Error stopping monitoring: {e}")
            return None

@app.route('/')
def root():
    """Root route - redirect to login if not authenticated, otherwise to home"""
    logger.debug("Accessing the root route.")
    if "role" not in session:
        logger.debug("No role found in session. Redirecting to login.")
        return redirect(url_for("login"))
    else:
        logger.debug("User authenticated. Redirecting to home.")
        return redirect(url_for("home"))

@app.route('/home', endpoint='home')
def index():
    logger.debug("Accessing the home route.")
    if "role" not in session:
        logger.debug("No role found in session. Redirecting to login.")
        return redirect(url_for("login"))
    logger.debug(f"User role in session: {session['role']}")
    return render_template("index.html", role=session["role"])

@app.route('/api/problems')
def get_problems():
    """Get all problems"""
    return jsonify(PROBLEMS)

@app.route('/api/problems/<int:problem_id>')
def get_problem(problem_id):
    """Get a specific problem"""
    try:
        problem_id = int(problem_id)
        if problem_id in PROBLEMS:
            return jsonify(PROBLEMS[problem_id])
        return jsonify({'error': 'Problem not found'}), 404
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid problem ID'}), 400

@app.route('/api/execute', methods=['POST'])
def execute_code():
    """Execute Python code"""
    data = request.json
    code = data.get('code', '')
    problem_id = data.get('problem_id')
    
    if not code:
        return jsonify({'error': 'No code provided'}), 400
    
    # Validate problem_id
    if problem_id is not None:
        try:
            problem_id = int(problem_id)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid problem ID'}), 400
    
    analysis = analyze_code(code)
    if problem_id and problem_id in PROBLEMS:
        # Test the function
        problem = PROBLEMS[problem_id]
        results = test_function(code, problem['function_name'], problem['test_cases'])
        
        return jsonify({
            'success': True,
            'results': results,
            'total_tests': len(results),
            'passed_tests': sum(1 for r in results if r['passed']),
            'analysis': analysis
        })
    else:
        # Just execute the code
        result = execute_python_code(code)
        result['analysis'] = analysis
        return jsonify(result)

@app.route('/api/run', methods=['POST'])
def run_code():
    """Run Python code without testing"""
    data = request.json
    code = data.get('code', '')
    
    if not code:
        return jsonify({'error': 'No code provided'}), 400
    
    result = execute_python_code(code)
    return jsonify(result)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        password = request.form.get("password")

        logger.debug(f"Login attempt with role: {role}, username: {username}")

        # Check credentials for any user
        user_found = None
        for user_key, user_data in CREDENTIALS.items():
            if username == user_data["username"] and password == user_data["password"]:
                user_found = user_data
                user_found["key"] = user_key
                break
        
        if user_found:
            session["role"] = user_found.get("role", "candidate")
            session["username"] = username
            session["user_key"] = user_found["key"]
            session["user_data"] = user_found
            logger.debug(f"Login successful for {username} with role {user_found.get('role')}. Redirecting.")
            
            # Redirect based on role
            if user_found.get("role") == "admin":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("home"))
        else:
            logger.debug("Invalid credentials provided.")
            return "Invalid credentials. Please try again.", 401

    logger.debug("Rendering login page.")
    return render_template("login.html")

@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("login"))

# Admin Routes
@app.route("/admin")
def admin_dashboard():
    """Admin dashboard"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("admin_dashboard.html", user_data=session.get('user_data'))

@app.route("/create_exam")
def create_exam_page():
    """Exam creation page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("create_exam.html")

@app.route("/api/admin/stats")
def admin_stats():
    """Get admin dashboard statistics"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exams = exam_manager.get_all_exams()
        total_exams = len(exams)
        active_exams = len([e for e in exams if e.get('is_active', True)])
        
        # Calculate average score across all completed exams
        all_results = []
        for exam in exams:
            results = exam_manager.get_exam_results(exam['id'])
            all_results.extend(results)
        
        avg_score = sum(r['percentage'] for r in all_results) / len(all_results) if all_results else 0
        
        return jsonify({
            'total_exams': total_exams,
            'active_exams': active_exams,
            'total_candidates': 3,
            'avg_score': round(avg_score, 1),
            'recent_activity': [
                {'time': '2 minutes ago', 'activity': 'Candidate1 completed Programming Exam'},
                {'time': '15 minutes ago', 'activity': 'Candidate2 started MCQ Test'},
                {'time': '1 hour ago', 'activity': 'New exam "Advanced Algorithms" created'}
            ]
        })
    except Exception as e:
        logger.error(f"Error getting admin stats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/create_exam", methods=["POST"])
def create_exam():
    """Create a new exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        exam_id = exam_manager.create_exam(
            title=data['title'],
            description=data.get('description', ''),
            exam_type=data['exam_type'],
            duration=int(data['duration']),
            total_marks=int(data['total_marks']),
            created_by=session.get('username', 'admin')
        )
        
        # Add questions if provided
        if 'questions' in data:
            for q in data['questions']:
                exam_manager.add_question(
                    exam_id=exam_id,
                    question_type=q['type'],
                    question_text=q['text'],
                    options=q.get('options'),
                    correct_answer=q.get('correct_answer'),
                    explanation=q.get('explanation'),
                    marks=q.get('marks', 1),
                    difficulty=q.get('difficulty', 'medium')
                )
        
        return jsonify({'success': True, 'exam_id': exam_id})
    except Exception as e:
        logger.error(f"Error creating exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/exams")
def get_all_exams():
    """Get all exams for admin"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exams = exam_manager.get_all_exams()
        return jsonify({'exams': exams})
    except Exception as e:
        logger.error(f"Error getting exams: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/exam/<int:exam_id>/results")
def get_exam_results(exam_id):
    """Get results for a specific exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        results = exam_manager.get_exam_results(exam_id)
        analytics = exam_manager.get_analytics_data(exam_id)
        return jsonify({'results': results, 'analytics': analytics})
    except Exception as e:
        logger.error(f"Error getting exam results: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/generate_report/<int:exam_id>", methods=["POST"])
def generate_ai_report(exam_id):
    """Generate AI-powered report for an exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exam_data = exam_manager.get_exam(exam_id)
        analytics_data = exam_manager.get_analytics_data(exam_id)
        
        if ollama_generator:
            report = ollama_generator.generate_exam_analysis_report(exam_data, analytics_data)
            return jsonify({'success': True, 'report': report})
        else:
            return jsonify({'error': 'AI report generator not available'}), 500
    except Exception as e:
        logger.error(f"Error generating AI report: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/publish_results/<int:exam_id>", methods=["POST"])
def publish_results(exam_id):
    """Publish results and send emails to candidates"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exam_data = exam_manager.get_exam(exam_id)
        results = exam_manager.get_exam_results(exam_id)
        
        sent_emails = []
        failed_emails = []
        
        for result in results:
            try:
                # Generate personalized feedback
                if ollama_generator:
                    feedback = ollama_generator.generate_candidate_feedback(result, exam_data)
                else:
                    feedback = f"Your score: {result['score']}/{result['total_marks']} ({result['percentage']:.1f}%)"
                
                # Send email (using the email reporter)
                email_data = {
                    'candidate_name': result['candidate_name'],
                    'candidate_email': result['candidate_email'],
                    'exam_title': exam_data['title'],
                    'score': result['score'],
                    'total_marks': result['total_marks'],
                    'percentage': result['percentage'],
                    'feedback': feedback
                }
                
                # For now, we'll simulate email sending
                # In production, integrate with your email system
                sent_emails.append(result['candidate_email'])
                
            except Exception as e:
                logger.error(f"Error sending email to {result['candidate_email']}: {e}")
                failed_emails.append(result['candidate_email'])
        
        return jsonify({
            'success': True,
            'sent_emails': sent_emails,
            'failed_emails': failed_emails,
            'message': f'Results published. Emails sent to {len(sent_emails)} candidates.'
        })
    except Exception as e:
        logger.error(f"Error publishing results: {e}")
        return jsonify({'error': str(e)}), 500

def rotate_log_if_needed(log_path, max_size_mb=10):
    """Rotate log file if it exceeds max size"""
    try:
        if os.path.exists(log_path):
            size_mb = os.path.getsize(log_path) / (1024 * 1024)
            if size_mb > max_size_mb:
                # Rotate: rename current log and create new one
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_path = f"{log_path}.{timestamp}.bak"
                os.rename(log_path, backup_path)
                logger.info(f"Rotated log file: {log_path} -> {backup_path}")
    except Exception as e:
        logger.error(f"Error rotating log file: {e}")

@app.route('/api/snapshot', methods=['POST'])
def snapshot():
    data = request.json
    logger.info(f"Snapshot: {data}")
    try:
        log_path = str(basedir / 'compiler' / 'snapshots.log')
        
        # Rotate log if too large
        rotate_log_if_needed(log_path, max_size_mb=10)
        
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f"{datetime.now()}: {json.dumps(data)}\n")

        # Optional: save base64 screenshot under static/snapshots/<folder>/<timestamp>.png
        saved_image_url = None
        image_data_b64 = data.get('screenshot') or data.get('image')
        if image_data_b64:
            # Normalize data URL (if provided as data:image/png;base64,XXX)
            if isinstance(image_data_b64, str) and image_data_b64.startswith('data:'):
                if ',base64,' in image_data_b64:
                    image_data_b64 = image_data_b64.split(',base64,', 1)[-1]
                elif ';base64,' in image_data_b64:
                    image_data_b64 = image_data_b64.split(';base64,', 1)[-1]
            try:
                import base64
                folder_name = data.get('folder') or 'general'
                target_dir = os.path.join('compiler', 'static', 'snapshots', folder_name)
                os.makedirs(target_dir, exist_ok=True)
                ts = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                rel_path = os.path.join('snapshots', folder_name, f'{ts}.png')
                abs_path = os.path.join('compiler', 'static', rel_path)
                with open(abs_path, 'wb') as imgf:
                    imgf.write(base64.b64decode(image_data_b64))
                saved_image_url = url_for('static', filename=rel_path).replace('\\', '/')
            except Exception as ie:
                logger.error(f"Error saving screenshot: {ie}")

        return jsonify({'success': True, 'image_url': saved_image_url})
    except Exception as e:
        logger.error(f"Error saving snapshot: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/user_role')
def get_user_role():
    return jsonify({'role': session.get('role', 'candidate')})

@app.route('/admin/snapshots')
def view_snapshots():
    if session.get('role') != 'developer':
        return jsonify({'error': 'Unauthorized'}), 403
    try:
        with open('compiler/snapshots.log', 'r') as f:
            snapshots = [line.strip() for line in f]
        return jsonify({'snapshots': snapshots})
    except Exception as e:
        logger.error(f"Error reading snapshots: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/exam_complete', methods=['POST'])
def exam_complete():
    """Handle exam completion and generate performance report"""
    try:
        data = request.json
        
        # Stop monitoring and get recording files
        monitoring_data = stop_monitoring()
        
        # Use the new module for complete analysis
        result = collect_and_analyze_exam(session_data=session, frontend_data=data)
        
        # Add monitoring data to result
        if monitoring_data:
            result['monitoring_data'] = monitoring_data
        
        return jsonify({
            'success': True,
            'analysis': result['analysis'],
            'email_sent': result['email_sent'],
            'monitoring_data': monitoring_data,
            'message': 'Exam completed and report generated'
        })
        
    except Exception as e:
        logger.error(f"Error completing exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/start_monitoring', methods=['POST'])
def start_exam_monitoring():
    """Start video and audio monitoring for exam"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        session_id = data.get('session_id', f"exam_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        # Start monitoring in a separate thread
        monitoring_thread = threading.Thread(target=start_monitoring, args=(session_id,))
        monitoring_thread.daemon = True
        monitoring_thread.start()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': 'Monitoring started successfully'
        })
        
    except Exception as e:
        logger.error(f"Error starting monitoring: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stop_monitoring', methods=['POST'])
def stop_exam_monitoring():
    """Stop video and audio monitoring"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        monitoring_data = stop_monitoring()
        
        # Create detailed response with file information
        response_data = {
            'success': True,
            'monitoring_data': monitoring_data,
            'message': 'Exam completed! Recordings have been saved successfully.'
        }
        
        # Add file information if available
        if monitoring_data:
            if monitoring_data.get('video_file'):
                response_data['video_file'] = monitoring_data['video_file']
            if monitoring_data.get('audio_file'):
                response_data['audio_file'] = monitoring_data['audio_file']
                response_data['message'] += f' Audio saved as single file: {os.path.basename(monitoring_data["audio_file"])}'
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error stopping monitoring: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/monitoring_status')
def get_monitoring_status():
    """Get current monitoring status"""
    video_status = get_video_status() if video_monitoring_active else {'is_recording': False}
    audio_status = get_audio_status() if audio_monitoring_active else {'is_recording': False}
    
    return jsonify({
        'video_monitoring': video_monitoring_active,
        'audio_monitoring': audio_monitoring_active,
        'video_status': video_status,
        'audio_status': audio_status,
        'session_id': current_session_id
    })

@app.route('/api/test_ollama', methods=['GET'])
def test_ollama():
    """Test Ollama connection"""
    try:
        result = exam_analyzer.test_connection()
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'Ollama connection error: {str(e)}'}), 500

@app.route('/api/test_email', methods=['POST'])
def test_email():
    """Test email configuration"""
    if session.get('role') != 'developer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        result = email_reporter.test_email_config()
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/start_advanced_audio', methods=['POST'])
def start_advanced_audio():
    """Start advanced audio analysis for multi-person and noise detection"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        advanced_audio_analyzer.start_analysis()
        return jsonify({'success': True, 'message': 'Advanced audio analysis started'})
    except Exception as e:
        logger.error(f"Error starting advanced audio analysis: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stop_advanced_audio', methods=['POST'])
def stop_advanced_audio():
    """Stop advanced audio analysis"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        advanced_audio_analyzer.stop_analysis()
        return jsonify({'success': True, 'message': 'Advanced audio analysis stopped'})
    except Exception as e:
        logger.error(f"Error stopping advanced audio analysis: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/advanced_audio_status')
def get_advanced_audio_status():
    """Get advanced audio analysis status and summary"""
    try:
        summary = advanced_audio_analyzer.get_analysis_summary()
        return jsonify(summary)
    except Exception as e:
        logger.error(f"Error getting advanced audio status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/suspicious_events')
def get_suspicious_events():
    """Get recent suspicious events from both audio and face mesh detection"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # Get audio suspicious events
        audio_events = list(advanced_audio_analyzer.suspicious_events)[-10:]  # Last 10 audio events
        
        # Get face mesh suspicious events
        face_events = list(face_mesh_detector.suspicious_events)[-10:]  # Last 10 face events
        
        # Combine and sort by timestamp
        all_events = audio_events + face_events
        all_events.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
        
        return jsonify({
            'suspicious_events': all_events[:20],  # Last 20 combined events
            'audio_events': len(audio_events),
            'face_events': len(face_events),
            'total_events': len(advanced_audio_analyzer.suspicious_events) + len(face_mesh_detector.suspicious_events)
        })
    except Exception as e:
        logger.error(f"Error getting suspicious events: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/start_face_mesh', methods=['POST'])
def start_face_mesh():
    """Start Google Face Mesh detection for head movement monitoring"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    if not FACE_MESH_AVAILABLE or not face_mesh_detector:
        return jsonify({'success': False, 'error': 'Face Mesh detection not available - MediaPipe not installed'}), 503
    
    try:
        face_mesh_detector.start_analysis()
        return jsonify({'success': True, 'message': 'Face Mesh detection started'})
    except Exception as e:
        logger.error(f"Error starting Face Mesh detection: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stop_face_mesh', methods=['POST'])
def stop_face_mesh():
    """Stop Google Face Mesh detection"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    if not FACE_MESH_AVAILABLE or not face_mesh_detector:
        return jsonify({'success': False, 'error': 'Face Mesh detection not available'}), 503
    
    try:
        face_mesh_detector.stop_analysis()
        return jsonify({'success': True, 'message': 'Face Mesh detection stopped'})
    except Exception as e:
        logger.error(f"Error stopping Face Mesh detection: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/face_mesh_status')
def get_face_mesh_status():
    """Get Face Mesh detection status and summary"""
    if not FACE_MESH_AVAILABLE or not face_mesh_detector:
        return jsonify({
            'error': 'Face Mesh detection not available - MediaPipe not installed',
            'available': False,
            'total_analyses': 0,
            'suspicious_events': 0
        })
    
    try:
        summary = face_mesh_detector.get_analysis_summary()
        summary['available'] = True
        return jsonify(summary)
    except Exception as e:
        logger.error(f"Error getting Face Mesh status: {e}")
        return jsonify({'error': str(e), 'available': False}), 500

@app.route('/api/suspicious_files')
def get_suspicious_files():
    """Get list of suspicious audio and video files"""
    if session.get('role') != 'developer':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        import os
        
        # Get suspicious audio files
        audio_dir = "compiler/suspicious_audio"
        video_dir = "compiler/suspicious_video"
        
        audio_files = []
        video_files = []
        
        if os.path.exists(audio_dir):
            for file in os.listdir(audio_dir):
                if file.endswith('.wav'):
                    filepath = os.path.join(audio_dir, file)
                    stat = os.stat(filepath)
                    audio_files.append({
                        'filename': file,
                        'size': stat.st_size,
                        'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        'path': filepath
                    })
        
        if os.path.exists(video_dir):
            for file in os.listdir(video_dir):
                if file.endswith('.avi'):
                    filepath = os.path.join(video_dir, file)
                    stat = os.stat(filepath)
                    video_files.append({
                        'filename': file,
                        'size': stat.st_size,
                        'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        'path': filepath
                    })
        
        return jsonify({
            'suspicious_audio_files': sorted(audio_files, key=lambda x: x['created'], reverse=True),
            'suspicious_video_files': sorted(video_files, key=lambda x: x['created'], reverse=True),
            'total_audio_files': len(audio_files),
            'total_video_files': len(video_files)
        })
        
    except Exception as e:
        logger.error(f"Error getting suspicious files: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)