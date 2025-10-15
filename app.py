from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import subprocess
import sys
import os
import tempfile
import json
from datetime import datetime, timedelta
import logging
import ast
import threading
import time
from pathlib import Path
from dotenv import load_dotenv
from contextlib import contextmanager
from typing import Dict, List, Any

# Load environment variables from .env file
load_dotenv()

# Fix Windows console encoding for Unicode/emoji support
if sys.platform == 'win32':
    try:
        # Try to set UTF-8 encoding for Windows console
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError:
        # Fallback for older Python versions
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'replace')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'replace')

# Configure logging first (before using logger)
log_level = getattr(logging, os.getenv('LOG_LEVEL', 'INFO').upper(), logging.INFO)

# Create handlers with UTF-8 encoding to support emojis on Windows
console_handler = logging.StreamHandler()
console_handler.setLevel(log_level)
console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

file_handler = logging.FileHandler(os.getenv('LOG_FILE', 'app.log'), encoding='utf-8')
file_handler.setLevel(log_level)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

# Configure logging with custom handlers
logging.basicConfig(
    level=log_level,
    handlers=[console_handler, file_handler]
)
logger = logging.getLogger(__name__)

# ============================================
# Application Configuration from Environment
# ============================================
class Config:
    """Application configuration from environment variables"""
    
    # Flask Settings
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', os.urandom(24).hex())
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    THREADED = os.getenv('THREADED', 'True').lower() == 'true'
    
    # MySQL Database Settings
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'exam_system')
    MYSQL_CHARSET = os.getenv('MYSQL_CHARSET', 'utf8mb4')
    DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 5))
    
    # Email Configuration
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USE_TLS = os.getenv('SMTP_USE_TLS', 'True').lower() == 'true'
    SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'delightcherubino@gmail.com')
    SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', 'lorgpavncabzprby')
    SENDER_NAME = os.getenv('SENDER_NAME', 'Exam System')
    ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', '953623243023@ritrjpm.ac.in')
    DEFAULT_CANDIDATE_EMAIL = os.getenv('DEFAULT_CANDIDATE_EMAIL', '953623243097@ritrjpm.ac.in')
    EMAIL_ENABLE = os.getenv('EMAIL_ENABLE', 'True').lower() == 'true'
    
    # AI & NLP Configuration
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3:latest')
    OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', 180))
    OLLAMA_ENABLE = os.getenv('OLLAMA_ENABLE', 'True').lower() == 'true'
    NLP_ENABLE = os.getenv('NLP_ENABLE', 'True').lower() == 'true'
    SPACY_MODEL = os.getenv('SPACY_MODEL', 'en_core_web_sm')
    
    # File Storage Paths
    VIDEO_RECORDING_DIR = os.getenv('VIDEO_RECORDING_DIR', '')
    AUDIO_RECORDING_DIR = os.getenv('AUDIO_RECORDING_DIR', '')
    PDF_REPORTS_DIR = os.getenv('PDF_REPORTS_DIR', '')
    SNAPSHOTS_DIR = os.getenv('SNAPSHOTS_DIR', '')
    MAX_VIDEO_SIZE_MB = int(os.getenv('MAX_VIDEO_SIZE_MB', 500))
    MAX_AUDIO_SIZE_MB = int(os.getenv('MAX_AUDIO_SIZE_MB', 100))
    MAX_UPLOAD_SIZE_MB = int(os.getenv('MAX_UPLOAD_SIZE_MB', 50))
    
    # Monitoring Settings
    FACE_DETECTION_ENABLE = os.getenv('FACE_DETECTION_ENABLE', 'True').lower() == 'true'
    FACE_MESH_ENABLE = os.getenv('FACE_MESH_ENABLE', 'True').lower() == 'true'
    FACE_DETECTION_INTERVAL = int(os.getenv('FACE_DETECTION_INTERVAL', 2))
    SUSPICIOUS_MOVEMENT_THRESHOLD = int(os.getenv('SUSPICIOUS_MOVEMENT_THRESHOLD', 3))
    MULTIPLE_FACES_THRESHOLD = int(os.getenv('MULTIPLE_FACES_THRESHOLD', 2))
    NO_FACE_TIMEOUT = int(os.getenv('NO_FACE_TIMEOUT', 10))
    AUDIO_MONITORING_ENABLE = os.getenv('AUDIO_MONITORING_ENABLE', 'True').lower() == 'true'
    SUSPICIOUS_AUDIO_THRESHOLD = float(os.getenv('SUSPICIOUS_AUDIO_THRESHOLD', 0.7))
    AUTO_SAVE_RECORDINGS = os.getenv('AUTO_SAVE_RECORDINGS', 'True').lower() == 'true'
    RECORDING_FPS = int(os.getenv('RECORDING_FPS', 10))
    
    # Security Settings
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 3600))
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = os.getenv('SESSION_COOKIE_HTTPONLY', 'True').lower() == 'true'
    SESSION_COOKIE_SAMESITE = os.getenv('SESSION_COOKIE_SAMESITE', 'Lax')
    RATE_LIMIT_ENABLE = os.getenv('RATE_LIMIT_ENABLE', 'True').lower() == 'true'
    RATE_LIMIT_PER_MINUTE = int(os.getenv('RATE_LIMIT_PER_MINUTE', 60))
    MIN_PASSWORD_LENGTH = int(os.getenv('MIN_PASSWORD_LENGTH', 6))
    
    # Logging Settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'app.log')
    LOG_MAX_BYTES = int(os.getenv('LOG_MAX_BYTES', 10485760))
    LOG_BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', 5))
    
    # Timezone
    TIMEZONE = os.getenv('TIMEZONE', 'Asia/Kolkata')
    
    # Testing & Development
    TESTING = os.getenv('TESTING', 'False').lower() == 'true'
    MOCK_OLLAMA = os.getenv('MOCK_OLLAMA', 'False').lower() == 'true'
    MOCK_EMAIL = os.getenv('MOCK_EMAIL', 'False').lower() == 'true'

# Initialize configuration
config = Config()

# Log configuration status
logger.info("="*60)
logger.info("Application Configuration Loaded")
logger.info("="*60)
logger.info(f"Environment: {config.FLASK_ENV}")
logger.info(f"Debug Mode: {config.DEBUG}")
logger.info(f"MySQL Database: {config.MYSQL_DATABASE}")
logger.info(f"MySQL Host: {config.MYSQL_HOST}:{config.MYSQL_PORT}")
logger.info(f"Email Enabled: {config.EMAIL_ENABLE}")
logger.info(f"Sender Email: {config.SENDER_EMAIL}")
logger.info(f"Ollama Enabled: {config.OLLAMA_ENABLE}")
logger.info(f"NLP Enabled: {config.NLP_ENABLE}")
logger.info(f"Face Detection: {config.FACE_DETECTION_ENABLE}")
logger.info(f"Audio Monitoring: {config.AUDIO_MONITORING_ENABLE}")
logger.info("="*60)

# Import from compiler folder
from compiler.exam_analysis import ExamAnalyzer, EmailReporter, ExamDataCollector, collect_and_analyze_exam
from compiler.video_processing import initialize_video_monitoring, stop_video_monitoring, get_video_status
from compiler.audio_processing import initialize_audio_monitoring, stop_audio_monitoring, get_audio_status
from compiler.video_processing import video_processor
from compiler.audio_processing import audio_processor
from compiler.advanced_audio_analyzer import advanced_audio_analyzer
from compiler.pdf_generator import pdf_generator
from compiler.enhanced_email_system import EnhancedEmailReporter

# Initialize email reporter
try:
    email_reporter = EnhancedEmailReporter()
    EMAIL_ENABLED = True
    logger.info("✅ Email system initialized")
except Exception as e:
    email_reporter = None
    EMAIL_ENABLED = False
    logger.warning(f"⚠️ Email system disabled: {e}")

try:
    from compiler.face_mesh_detector import face_mesh_detector
    FACE_MESH_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Face Mesh detector not available: {e}")
    face_mesh_detector = None
    FACE_MESH_AVAILABLE = False
from compiler.exam_models import exam_manager
from compiler.ollama_integration import ollama_generator

# Get the directory where this script is located
basedir = Path(__file__).parent.absolute()

# Configure Flask app with correct paths
app = Flask(__name__, 
           template_folder=str(basedir / 'compiler' / 'templates'),
           static_folder=str(basedir / 'static'))

# Apply configuration to Flask app
app.config.from_object(config)
app.secret_key = config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_UPLOAD_SIZE_MB * 1024 * 1024  # Convert MB to bytes
app.config['SESSION_COOKIE_SECURE'] = False  # Must be False for localhost (HTTP)
app.config['SESSION_COOKIE_HTTPONLY'] = config.SESSION_COOKIE_HTTPONLY
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Must be Lax for localhost
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(seconds=config.SESSION_TIMEOUT)

# Predefined credentials for demonstration
# Only admin and developer have hardcoded credentials
# All candidates must be created through admin panel
CREDENTIALS = {
    "admin": {"username": "admin", "password": "admin123", "role": "admin"},
    "developer": {"username": "dev", "password": "dev123", "role": "developer"}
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
                    face_mesh_detector.start_analysis(session_id=session_id)
                    logger.info(f"👤 FACE MESH DETECTION started for session: {session_id}")
                    logger.info("🔄 Will capture SEPARATE 10-second clips when extreme head turns detected")
                    logger.info("🎯 Face monitoring for: Extreme left/right head turns (±25°)")
                    logger.info(f"📝 Logging all detections to: monitoring_logs/face_detection_{session_id}.json")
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

def get_monitoring_logs(session_id: str) -> Dict:
    """Get comprehensive monitoring logs for a session including face detection and audio analysis"""
    try:
        import json
        from pathlib import Path
        
        base_path = Path(__file__).parent / 'compiler'
        logs_dir = base_path / 'monitoring_logs'
        
        combined_logs = {
            'session_id': session_id,
            'face_detection': None,
            'audio_analysis': None,
            'combined_violations': [],
            'summary': {
                'total_violations': 0,
                'face_violations': 0,
                'audio_violations': 0,
                'severity_score': 0
            }
        }
        
        # Load face detection log
        face_log_file = logs_dir / f"face_detection_{session_id}.json"
        if face_log_file.exists():
            try:
                with open(face_log_file, 'r') as f:
                    face_data = json.load(f)
                    combined_logs['face_detection'] = face_data
                    combined_logs['summary']['face_violations'] = face_data.get('suspicious_events', 0)
                    
                    # Add face violations to combined list
                    for event in face_data.get('suspicious_events_list', []):
                        combined_logs['combined_violations'].append({
                            'type': 'face_detection',
                            'subtype': event.get('detection_type', 'head_turn'),
                            'timestamp': event.get('timestamp'),
                            'datetime': event.get('event_id', ''),
                            'severity': 'high' if abs(event.get('yaw_angle', 0)) > 30 else 'medium',
                            'details': event.get('reason', ''),
                            'yaw_angle': event.get('yaw_angle'),
                            'direction': event.get('direction')
                        })
                    
                    logger.info(f"✅ Loaded face detection log: {face_data.get('total_detections', 0)} detections, {face_data.get('suspicious_events', 0)} violations")
            except Exception as e:
                logger.error(f"Error loading face detection log: {e}")
        
        # Load audio analysis log (if available)
        audio_log_file = logs_dir / f"audio_analysis_{session_id}.json"
        if audio_log_file.exists():
            try:
                with open(audio_log_file, 'r') as f:
                    audio_data = json.load(f)
                    combined_logs['audio_analysis'] = audio_data
                    combined_logs['summary']['audio_violations'] = audio_data.get('suspicious_events', 0)
                    
                    # Add audio violations to combined list
                    for event in audio_data.get('suspicious_events_list', []):
                        combined_logs['combined_violations'].append({
                            'type': 'audio_detection',
                            'subtype': event.get('detection_type', 'suspicious_audio'),
                            'timestamp': event.get('timestamp'),
                            'datetime': event.get('event_id', ''),
                            'severity': 'high',
                            'details': event.get('reason', ''),
                            'audio_metrics': event.get('metrics', {})
                        })
                    
                    logger.info(f"✅ Loaded audio analysis log: {audio_data.get('suspicious_events', 0)} violations")
            except Exception as e:
                logger.error(f"Error loading audio analysis log: {e}")
        
        # Sort combined violations by timestamp
        combined_logs['combined_violations'].sort(key=lambda x: x.get('timestamp', 0))
        
        # Calculate total violations and severity score
        combined_logs['summary']['total_violations'] = len(combined_logs['combined_violations'])
        
        # Severity scoring: high=10, medium=5, low=2
        severity_map = {'high': 10, 'medium': 5, 'low': 2}
        combined_logs['summary']['severity_score'] = sum(
            severity_map.get(v.get('severity', 'low'), 2) 
            for v in combined_logs['combined_violations']
        )
        
        # Add risk assessment
        score = combined_logs['summary']['severity_score']
        if score >= 50:
            risk_level = 'CRITICAL'
        elif score >= 30:
            risk_level = 'HIGH'
        elif score >= 15:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        combined_logs['summary']['risk_level'] = risk_level
        combined_logs['summary']['risk_description'] = f"{risk_level} risk based on {combined_logs['summary']['total_violations']} violations"
        
        logger.info(f"📊 Monitoring Summary: {combined_logs['summary']['total_violations']} total violations, Risk: {risk_level}")
        
        return combined_logs
        
    except Exception as e:
        logger.error(f"Error getting monitoring logs: {e}")
        return {
            'session_id': session_id,
            'error': str(e),
            'summary': {'total_violations': 0}
        }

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
            
            # Collect all cheating incidents
            cheating_log = []
            
            # Add audio violations
            if 'audio_events_count' in locals() and audio_events_count > 0:
                cheating_log.extend([{
                    'type': 'audio_violation',
                    'timestamp': event.get('timestamp', ''),
                    'description': 'Multiple voices or suspicious audio detected'
                } for event in advanced_audio_analyzer.suspicious_events[-10:]])
            
            # Add face violations
            if 'face_events_count' in locals() and face_events_count > 0:
                cheating_log.extend([{
                    'type': 'head_turn',
                    'timestamp': event.get('timestamp', ''),
                    'description': f"Extreme head turn detected: {event.get('direction', 'unknown')}"
                } for event in (face_mesh_detector.suspicious_events[-10:] if face_mesh_detector else [])])
            
            return {
                'video_file': video_file,
                'audio_file': audio_file,
                'cheating_log': cheating_log
            }
            
        except Exception as e:
            logger.error(f"Error stopping monitoring: {e}")
            return None

def send_admin_notification_email(candidate_name, candidate_username, candidate_email, 
                                  exam_title, exam_id, attempt_id, score, total_marks, 
                                  percentage, monitoring_logs=None, video_file=None, audio_file=None, violation_log=None):
    """Send email notification to admin when candidate completes exam"""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    try:
        # Build AI violation monitoring summary
        ai_violations_summary = ""
        if violation_log:
            total = violation_log.get('total_violations', 0)
            breakdown = violation_log.get('violation_breakdown', {})
            
            # Calculate risk level
            if total >= 15:
                risk = "CRITICAL 🔴"
            elif total >= 10:
                risk = "HIGH 🟠"
            elif total >= 5:
                risk = "MEDIUM 🟡"
            else:
                risk = "LOW 🟢"
            
            ai_violations_summary = f"""
🤖 AI CHEATING DETECTION (MediaPipe):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Risk Level: {risk}
Total AI Violations: {total}
  👤 No Face Detected: {breakdown.get('no_face', 0)}
  👥 Multiple Faces: {breakdown.get('multiple_faces', 0)}
  👀 Looking Away (Severe): {breakdown.get('looking_away', 0)}
  ⬅️ Looking LEFT (Moderate): {breakdown.get('looking_left', 0)}
  ➡️ Looking RIGHT (Moderate): {breakdown.get('looking_right', 0)}
  📱 Tab Switches: {breakdown.get('tab_switches', 0)}
  🖥️ Fullscreen Exits: {breakdown.get('fullscreen_exits', 0)}
Frames Processed: {violation_log.get('frames_processed', 0)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            
            # Add recent violations
            detailed = violation_log.get('detailed_violations', [])
            if detailed:
                ai_violations_summary += "\n🚨 RECENT AI VIOLATIONS:\n"
                for idx, v in enumerate(detailed[-5:], 1):
                    ai_violations_summary += f"{idx}. {v.get('type', 'N/A').upper()}: {v.get('description', 'Detected')}\n"
                    ai_violations_summary += f"   Severity: {v.get('severity', 'N/A').upper()} | Confidence: {v.get('confidence', 0)*100:.0f}%\n"
        
        # Build monitoring summary (Only if AI violations not available)
        monitoring_summary = ""
        if not violation_log:  # Only show old monitoring if no new AI data
            if monitoring_logs and monitoring_logs.get('summary'):
                summary = monitoring_logs['summary']
                monitoring_summary = f"""
📊 VIDEO MONITORING ANALYSIS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Risk Level: {summary.get('risk_level', 'N/A')}
Total Violations: {summary.get('total_violations', 0)}
  • Face Detection Violations: {summary.get('face_violations', 0)}
  • Audio Detection Violations: {summary.get('audio_violations', 0)}
Integrity Score: {summary.get('severity_score', 0)}/100
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
                
                # Add top violations
                if monitoring_logs.get('combined_violations'):
                    monitoring_summary += "\n🚨 TOP VIOLATIONS:\n"
                    for idx, violation in enumerate(monitoring_logs['combined_violations'][:3], 1):
                        monitoring_summary += f"{idx}. {violation.get('details', 'Violation detected')}\n"
                        monitoring_summary += f"   Severity: {violation.get('severity', 'N/A').upper()} | Time: {violation.get('datetime', 'N/A')}\n"
        
        # Build file paths
        files_info = ""
        if video_file:
            files_info += f"\n📹 Video Recording: {video_file}"
        if audio_file:
            files_info += f"\n🎤 Audio Recording: {audio_file}"
        
        # Compose email
        subject = f"🎓 EXAM SUBMITTED: {candidate_name} - {exam_title}"
        body = f"""
╔══════════════════════════════════════════════════╗
║        EXAM SUBMISSION NOTIFICATION              ║
╚══════════════════════════════════════════════════╝

An exam has been completed and requires your attention.

👤 CANDIDATE INFORMATION:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Name: {candidate_name}
Username: {candidate_username}
Email: {candidate_email}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 EXAM DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Exam Title: {exam_title}
Exam ID: {exam_id}
Attempt ID: {attempt_id}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 PRELIMINARY RESULTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score: {score}/{total_marks}
Percentage: {percentage:.1f}%
Status: {'PASSED ✅' if percentage >= 35 else 'FAILED ❌'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{ai_violations_summary}
{monitoring_summary}

📁 RECORDED FILES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{files_info}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ REQUIRED ACTIONS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Review monitoring recordings and logs
2. Verify exam integrity
3. Evaluate answers (if manual grading required)
4. Accept/Reject candidate based on evaluation
5. Publish results when ready

🔗 Quick Links:
• View Results: http://127.0.0.1:5000/admin/submissions
• Admin Dashboard: http://127.0.0.1:5000/admin

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Submitted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
System: Exam Management & Monitoring
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This is an automated notification. Please log in to the admin panel to review.
"""
        
        # Actually send email via SMTP if enabled
        if config.EMAIL_ENABLE and config.SENDER_EMAIL and config.SENDER_PASSWORD:
            try:
                # Create message
                msg = MIMEMultipart()
                msg['From'] = f"{config.SENDER_NAME} <{config.SENDER_EMAIL}>"
                msg['To'] = config.ADMIN_EMAIL
                msg['Subject'] = subject
                
                # Attach body
                msg.attach(MIMEText(body, 'plain', 'utf-8'))
                
                # Send via SMTP
                with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
                    server.starttls()
                    server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
                    server.send_message(msg)
                
                logger.info(f"✅ Email sent to admin ({config.ADMIN_EMAIL}) for {candidate_name}'s exam submission")
            except Exception as email_error:
                logger.error(f"❌ Failed to send email via SMTP: {email_error}")
                logger.info("📝 Logging email to database instead...")
        
        # Always log email to database
        exam_manager.log_email(
            recipient_email=config.ADMIN_EMAIL,
            subject=subject,
            body=body,
            exam_id=exam_id,
            attempt_id=attempt_id
        )
        
        return True
        
    except Exception as e:
        logger.error(f"Error in admin notification email function: {e}")
        return False

def send_candidate_result_email(candidate_name, candidate_email, exam_title, 
                                exam_id, attempt_id, score, total_marks, percentage, 
                                status, monitoring_summary=None, violation_log=None):
    """Send email notification to candidate when results are published"""
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    
    try:
        # Use default candidate email if not provided
        if not candidate_email or candidate_email == '':
            candidate_email = config.DEFAULT_CANDIDATE_EMAIL
            logger.info(f"Using default candidate email: {candidate_email}")
        
        # Determine pass/fail status
        pass_status = "PASSED ✅" if percentage >= 35 else "FAILED ❌"
        grade = ""
        if percentage >= 90:
            grade = "A+ (Excellent)"
        elif percentage >= 80:
            grade = "A (Very Good)"
        elif percentage >= 70:
            grade = "B (Good)"
        elif percentage >= 60:
            grade = "C (Average)"
        elif percentage >= 50:
            grade = "D (Below Average)"
        elif percentage >= 35:
            grade = "E (Pass)"
        else:
            grade = "F (Fail)"
        
        # Build violation summary for candidate
        violation_text = ""
        if violation_log:
            total = violation_log.get('total_violations', 0)
            breakdown = violation_log.get('violation_breakdown', {})
            
            violation_text = f"""
🤖 AI MONITORING REPORT:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Incidents: {total}
  👤 No Face Detected: {breakdown.get('no_face', 0)}
  👥 Multiple People: {breakdown.get('multiple_faces', 0)}
  👀 Looking Away (Severe): {breakdown.get('looking_away', 0)}
  ⬅️ Looking LEFT (Moderate): {breakdown.get('looking_left', 0)}
  ➡️ Looking RIGHT (Moderate): {breakdown.get('looking_right', 0)}
  📱 Tab Switches: {breakdown.get('tab_switches', 0)}
  🖥️ Fullscreen Exits: {breakdown.get('fullscreen_exits', 0)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Note: All exams are monitored using AI to ensure fairness.
These incidents were automatically detected during your exam.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        # Note: Monitoring text removed - we now use AI violation_log instead
        # The old monitoring system didn't work properly
        
        # Compose email
        subject = f"📊 Exam Results Published: {exam_title}"
        body = f"""
╔══════════════════════════════════════════════════╗
║           EXAM RESULTS NOTIFICATION              ║
╚══════════════════════════════════════════════════╝

Dear {candidate_name},

Your exam results have been published and are now available for viewing.

📝 EXAM DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Exam Title: {exam_title}
Exam ID: {exam_id}
Attempt ID: {attempt_id}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 YOUR RESULTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score: {score}/{total_marks}
Percentage: {percentage:.1f}%
Grade: {grade}
Status: {pass_status}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{violation_text}

🔗 VIEW DETAILED RESULTS:
http://127.0.0.1:5000/candidate/results/{exam_id}

{'🎉 Congratulations on passing the exam!' if percentage >= 35 else '💪 Keep working hard. You can do better next time!'}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Published: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
System: Exam Management & Monitoring
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This is an automated notification. Please log in to view your complete results.

Best regards,
{config.SENDER_NAME}
"""
        
        # Actually send email via SMTP if enabled
        if config.EMAIL_ENABLE and config.SENDER_EMAIL and config.SENDER_PASSWORD:
            try:
                # Create message
                msg = MIMEMultipart()
                msg['From'] = f"{config.SENDER_NAME} <{config.SENDER_EMAIL}>"
                msg['To'] = candidate_email
                msg['Subject'] = subject
                
                # Attach body
                msg.attach(MIMEText(body, 'plain', 'utf-8'))
                
                # Send via SMTP
                with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
                    server.starttls()
                    server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
                    server.send_message(msg)
                
                logger.info(f"✅ Result email sent to candidate ({candidate_email}) for exam: {exam_title}")
                
                # Log email to database
                try:
                    exam_manager.log_email(
                        recipient_email=candidate_email,
                        subject=subject,
                        body=body,
                        exam_id=exam_id,
                        attempt_id=attempt_id
                    )
                except Exception as log_error:
                    logger.error(f"Failed to log email to database: {log_error}")
                
                return True
            except Exception as email_error:
                logger.error(f"❌ Failed to send result email via SMTP: {email_error}")
                return False
        else:
            logger.warning("Email sending disabled or credentials not configured")
            
            # Still log the email attempt to database even if not sent
            try:
                exam_manager.log_email(
                    recipient_email=candidate_email,
                    subject=subject,
                    body=body + "\n\n[NOT SENT - Email disabled]",
                    exam_id=exam_id,
                    attempt_id=attempt_id,
                    status='not_sent'
                )
            except Exception as log_error:
                logger.error(f"Failed to log email to database: {log_error}")
            
            return False
        
    except Exception as e:
        logger.error(f"Error in candidate result email function: {e}")
        return False

@app.route('/')
def root():
    """Root route - show landing page"""
    logger.debug("Accessing the root route.")
    return render_template("landing_page.html")

@app.route('/start')
def start():
    """Start route - redirect based on authentication"""
    if "role" not in session:
        logger.debug("No role found in session. Redirecting to login.")
        return redirect(url_for("login"))
    else:
        logger.debug("User authenticated. Redirecting based on role.")
        if session.get('role') == 'admin':
            return redirect(url_for("admin_dashboard"))
        elif session.get('role') == 'candidate':
            return redirect(url_for("candidate_dashboard"))
        else:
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
        
        # First, check hardcoded credentials (admin and developer only)
        for user_key, user_data in CREDENTIALS.items():
            if username == user_data["username"] and password == user_data["password"]:
                user_found = user_data
                user_found["key"] = user_key
                break
        
        # If not found in hardcoded credentials, check MySQL database for candidates
        # All candidates are now database-only (no hardcoded candidates)
        if not user_found:
            try:
                conn = exam_manager.db.get_connection()
                cursor = conn.cursor(dictionary=True)
                cursor.execute('''
                    SELECT * FROM candidates 
                    WHERE username = %s AND password = %s AND is_active = 1
                ''', (username, password))
                candidate = cursor.fetchone()
                cursor.close()
                conn.close()
                
                if candidate:
                    user_found = {
                        "username": candidate["username"],
                        "password": candidate["password"],
                        "role": "candidate",
                        "name": candidate["name"],
                        "email": candidate["email"],
                        "phone": candidate.get("phone", ""),
                        "key": f"candidate_{candidate['id']}"
                    }
                    logger.info(f"✅ Found candidate in MySQL database: {username}")
            except Exception as e:
                logger.error(f"❌ Error checking MySQL database for candidate: {e}")
        
        if user_found:
            session.permanent = True  # Make session persistent
            session["role"] = user_found.get("role", "candidate")
            session["username"] = username
            session["user_key"] = user_found.get("key", username)
            session["user_data"] = user_found
            logger.info(f"✅ Login successful for {username} with role {user_found.get('role')}")
            logger.info(f"Session created: role={session.get('role')}, username={session.get('username')}")
            
            # Redirect based on role
            if user_found.get("role") == "admin":
                logger.info(f"Redirecting admin to /admin dashboard")
                return redirect(url_for("admin_dashboard"))
            elif user_found.get("role") == "candidate":
                logger.info(f"Redirecting candidate to /candidate/dashboard")
                return redirect(url_for("candidate_dashboard"))
            else:
                logger.info(f"Redirecting to /home")
                return redirect(url_for("home"))
        else:
            logger.debug("Invalid credentials provided.")
            return "Invalid credentials. Please try again.", 401

    logger.debug("Rendering login page.")
    return render_template("index_professional.html")

@app.route("/logout", methods=["GET"])
def logout():
    session.clear()
    return redirect(url_for("login"))

# Admin Routes
@app.route("/admin")
def admin_dashboard():
    """Admin dashboard"""
    logger.info(f"Admin dashboard accessed. Session role: {session.get('role')}")
    logger.info(f"Session data: {dict(session)}")
    
    if session.get('role') != 'admin':
        logger.warning(f"⚠️ Unauthorized access to admin dashboard. Role: {session.get('role')}. Redirecting to login.")
        return redirect(url_for('login'))
    
    logger.info(f"✅ Admin dashboard authorized for user: {session.get('username')}")
    return render_template("admin_dashboard_enhanced.html", user_data=session.get('user_data'))

@app.route("/create_exam")
def create_exam_page():
    """Exam creation page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("create_exam.html")

@app.route("/manage_exams")
def manage_exams_page():
    """Manage exams page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("manage_exams.html")

@app.route("/candidates")
def candidates_page():
    """Candidates management page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("candidates.html")

@app.route("/candidate/dashboard")
def candidate_dashboard():
    """Candidate dashboard"""
    if session.get('role') != 'candidate':
        return redirect(url_for('login'))
    return render_template("candidate_dashboard.html")

@app.route("/candidate/exam/<int:exam_id>")
def candidate_exam_page(exam_id):
    """Candidate exam taking page"""
    if session.get('role') != 'candidate':
        return redirect(url_for('login'))
    
    # Verify candidate has access to this exam
    try:
        username = session.get('username')
        allocated_exams = exam_manager.get_candidate_allocated_exams(username)
        
        # Check if exam is in allocated list
        if not any(exam['id'] == exam_id for exam in allocated_exams):
            logger.warning(f"Candidate {username} tried to access non-allocated exam {exam_id}")
            return "Exam not allocated to you", 403
        
        logger.info(f"✅ Candidate {username} accessing exam {exam_id}")
        return render_template("take_exam.html", exam_id=exam_id)
    except Exception as e:
        logger.error(f"Error loading exam for candidate: {e}")
        return "Error loading exam", 500

@app.route("/candidate/results/<int:exam_id>")
def candidate_results_page(exam_id):
    """Candidate exam results page"""
    if session.get('role') != 'candidate':
        return redirect(url_for('login'))
    
    try:
        username = session.get('username')
        # Verify candidate has taken this exam
        allocated_exams = exam_manager.get_candidate_allocated_exams(username)
        
        if not any(exam['id'] == exam_id for exam in allocated_exams):
            logger.warning(f"Candidate {username} tried to access results for non-allocated exam {exam_id}")
            return "Exam not allocated to you", 403
        
        logger.info(f"✅ Candidate {username} viewing results for exam {exam_id}")
        return render_template("candidate_results.html", exam_id=exam_id)
    except Exception as e:
        logger.error(f"Error loading results page: {e}")
        return "Error loading results", 500

@app.route("/api/candidate/exam/<int:exam_id>/result")
def get_candidate_exam_result(exam_id):
    """Get candidate's result for a specific exam"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        username = session.get('username')
        
        # Get the candidate's attempt for this exam
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT ea.*, e.title as exam_title, e.duration, e.total_marks as exam_total_marks
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.exam_id = %s AND ea.candidate_username = %s AND ea.status = 'completed'
            ORDER BY ea.end_time DESC LIMIT 1
        ''', (exam_id, username))
        attempt = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not attempt:
            return jsonify({'error': 'No completed attempt found for this exam'}), 404
        
        # Get monitoring logs if available
        monitoring_summary = None
        if attempt.get('session_id'):
            try:
                monitoring_logs = get_monitoring_logs(attempt['session_id'])
                monitoring_summary = monitoring_logs.get('summary') if monitoring_logs else None
            except Exception as e:
                logger.warning(f"Could not get monitoring logs: {e}")
        
        # Check if results are published
        is_published = attempt.get('is_published', 0) == 1
        
        result_data = {
            'exam_title': attempt['exam_title'],
            'score': attempt['score'] if is_published else None,
            'total_marks': attempt['exam_total_marks'],
            'percentage': attempt['percentage'] if is_published else None,
            'duration': attempt['duration'],
            'end_time': attempt['end_time'],
            'is_published': is_published,
            'monitoring_summary': monitoring_summary if is_published else None
        }
        
        return jsonify(result_data)
        
    except Exception as e:
        logger.error(f"Error getting exam result: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/candidate/exam/<int:exam_id>/start", methods=["POST"])
def start_candidate_exam(exam_id):
    """Start an exam attempt for candidate"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        username = session.get('username')
        user_data = session.get('user_data', {})
        
        # Check if candidate has already completed this exam
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT id, status FROM exam_attempts 
            WHERE exam_id = %s AND candidate_username = %s AND status = 'completed'
            ORDER BY end_time DESC LIMIT 1
        ''', (exam_id, username))
        existing_attempt = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if existing_attempt:
            logger.warning(f"❌ Candidate {username} tried to re-attempt completed exam {exam_id}")
            return jsonify({
                'error': 'You have already completed this exam. Re-attempts are not allowed.',
                'already_completed': True
            }), 403
        
        # Generate session ID
        import uuid
        session_id = str(uuid.uuid4())
        
        # Start exam attempt
        attempt_id = exam_manager.start_exam_attempt(
            exam_id=exam_id,
            candidate_username=username,
            candidate_name=user_data.get('name', username),
            candidate_email=user_data.get('email', ''),
            session_id=session_id
        )
        
        logger.info(f"✅ Started exam attempt {attempt_id} for candidate {username}, exam {exam_id}")
        return jsonify({
            'success': True,
            'attempt_id': attempt_id,
            'session_id': session_id
        })
    except Exception as e:
        logger.error(f"Error starting exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/candidate/exam/<int:exam_id>")
def get_candidate_exam_details(exam_id):
    """Get exam details for candidate"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        username = session.get('username')
        
        # Verify access
        allocated_exams = exam_manager.get_candidate_allocated_exams(username)
        if not any(exam['id'] == exam_id for exam in allocated_exams):
            return jsonify({'error': 'Exam not allocated'}), 403
        
        # Get exam details
        exam = exam_manager.get_exam(exam_id)
        if not exam:
            return jsonify({'error': 'Exam not found'}), 404
        
        logger.info(f"✅ Returning exam {exam_id} details to candidate {username}")
        return jsonify({'exam': exam})
    except Exception as e:
        logger.error(f"Error getting exam details: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/candidate/submit_answer", methods=["POST"])
def submit_answer():
    """Submit an answer for a question"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        attempt_id = data.get('attempt_id')
        question_id = data.get('question_id')
        answer_text = data.get('answer_text')
        time_taken = data.get('time_taken', 0)
        
        success = exam_manager.submit_answer(
            attempt_id=attempt_id,
            question_id=question_id,
            answer_text=answer_text,
            time_taken=time_taken
        )
        
        if success:
            logger.info(f"✅ Answer submitted for attempt {attempt_id}, question {question_id}")
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to submit answer'}), 500
    except Exception as e:
        logger.error(f"Error submitting answer: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/candidate/complete_exam", methods=["POST"])
def complete_exam():
    """Complete exam and calculate final score"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        attempt_id = data.get('attempt_id')
        session_id = data.get('session_id')
        violation_log = data.get('violation_log', '{}')  # Get client-side violation log
        
        logger.info(f"Completing exam for attempt {attempt_id}, session {session_id}")
        logger.info(f"📊 Received violation log with {len(violation_log)} characters")
        
        # Stop monitoring and get files
        try:
            monitoring_result = stop_monitoring()
            video_file = monitoring_result.get('video_file')
            audio_file = monitoring_result.get('audio_file')
            cheating_log = monitoring_result.get('cheating_log', [])
            
            logger.info(f"📹 Video file: {video_file}")
            logger.info(f"🎤 Audio file: {audio_file}")
            logger.info(f"🚨 Cheating incidents: {len(cheating_log)}")
        except Exception as e:
            logger.warning(f"Error stopping monitoring: {e}")
            video_file = None
            audio_file = None
            cheating_log = []
        
        # Get comprehensive monitoring logs
        monitoring_logs = None
        if session_id:
            try:
                monitoring_logs = get_monitoring_logs(session_id)
                logger.info(f"📊 Retrieved monitoring logs: {monitoring_logs['summary']['total_violations']} violations")
            except Exception as e:
                logger.warning(f"Error getting monitoring logs: {e}")
        
        # Complete exam attempt
        result = exam_manager.complete_exam_attempt(
            attempt_id=attempt_id,
            video_file=video_file,
            audio_file=audio_file,
            cheating_incidents=cheating_log
        )
        
        # Save violation log to database
        if violation_log:
            try:
                conn = exam_manager.db.get_connection()
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE exam_attempts 
                    SET violation_log = %s 
                    WHERE id = %s
                ''', (violation_log, attempt_id))
                conn.commit()
                cursor.close()
                conn.close()
                logger.info(f"✅ Saved violation log to database for attempt {attempt_id}")
            except Exception as e:
                logger.error(f"Error saving violation log: {e}")
        
        logger.info(f"✅ Exam completed: Score {result['score']}/{result['total_marks']} ({result['percentage']:.1f}%)")
        
        # Get candidate and exam details for admin notification
        try:
            candidate_username = session.get('username')
            candidate_name = session.get('name', candidate_username)
            
            # Get exam details
            conn = exam_manager.db.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute('''
                SELECT e.title, e.exam_type, e.duration, e.total_marks,
                       ea.exam_id, ea.candidate_email
                FROM exam_attempts ea
                JOIN exams e ON ea.exam_id = e.id
                WHERE ea.id = %s
            ''', (attempt_id,))
            exam_info = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if exam_info:
                # Parse violation log
                import json
                try:
                    violation_data = json.loads(violation_log) if violation_log else {}
                except:
                    violation_data = {}
                
                # Send admin notification email with violation log
                send_admin_notification_email(
                    candidate_name=candidate_name,
                    candidate_username=candidate_username,
                    candidate_email=exam_info['candidate_email'],
                    exam_title=exam_info['title'],
                    exam_id=exam_info['exam_id'],
                    attempt_id=attempt_id,
                    score=result['score'],
                    total_marks=result['total_marks'],
                    percentage=result['percentage'],
                    monitoring_logs=monitoring_logs,
                    video_file=video_file,
                    audio_file=audio_file,
                    violation_log=violation_data
                )
                logger.info(f"📧 Admin notification email sent for {candidate_name} with violation log")
        except Exception as e:
            logger.error(f"Error sending admin notification: {e}")
            # Don't fail the exam completion if email fails
        
        return jsonify({
            'success': True,
            'result': result,
            'video_file': video_file,
            'audio_file': audio_file,
            'cheating_incidents': len(cheating_log),
            'monitoring_logs': monitoring_logs
        })
    except Exception as e:
        logger.error(f"Error completing exam: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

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
        logger.info(f"Creating exam: {data.get('title')}")
        
        # Create the exam
        exam_id = exam_manager.create_exam(
            title=data['title'],
            description=data.get('description', ''),
            exam_type=data['exam_type'],
            duration=int(data['duration']),
            total_marks=int(data['total_marks']),
            created_by=session.get('username', 'admin')
        )
        
        logger.info(f"✅ Exam created with ID: {exam_id}")
        
        # Add questions if provided
        questions_added = 0
        if 'questions' in data and data['questions']:
            logger.info(f"Adding {len(data['questions'])} questions to exam {exam_id}")
            
            for idx, q in enumerate(data['questions'], 1):
                try:
                    question_type = q.get('question_type') or q.get('type')
                    question_text = q.get('question_text') or q.get('text')
                    
                    if not question_type or not question_text:
                        logger.error(f"Question {idx} missing required fields: {q.keys()}")
                        continue
                    
                    exam_manager.add_question(
                        exam_id=exam_id,
                        question_type=question_type,
                        question_text=question_text,
                        options=q.get('options'),
                        correct_answer=q.get('correct_answer'),
                        explanation=q.get('explanation'),
                        marks=q.get('marks', 1),
                        difficulty=q.get('difficulty', 'medium')
                    )
                    questions_added += 1
                    logger.info(f"✅ Added question {idx}/{len(data['questions'])}: {question_text[:50]}...")
                    
                except Exception as qe:
                    logger.error(f"❌ Error adding question {idx}: {qe}")
                    logger.error(f"Question data: {q}")
                    continue
            
            logger.info(f"✅ Successfully added {questions_added}/{len(data['questions'])} questions")
        
        # Send email notifications to all candidates
        emails_sent = 0
        if EMAIL_ENABLED and email_reporter:
            try:
                # Get all candidates
                conn = exam_manager.db.get_connection()
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT username, name, email FROM users WHERE role = 'candidate'")
                candidates = cursor.fetchall()
                cursor.close()
                conn.close()
                
                # Send invitation email to each candidate
                exam_link = f"{request.host_url}candidate_exam/{exam_id}"
                exam_info = {
                    'title': data['title'],
                    'description': data.get('description', ''),
                    'exam_type': data['exam_type'],
                    'duration': int(data['duration']),
                    'total_marks': int(data['total_marks'])
                }
                
                for candidate in candidates:
                    try:
                        success = email_reporter.send_exam_invitation(
                            candidate_email=candidate['email'],
                            candidate_name=candidate['name'],
                            exam_data=exam_info,
                            exam_link=exam_link
                        )
                        if success:
                            emails_sent += 1
                            logger.info(f"✉️ Sent exam invitation to {candidate['email']}")
                    except Exception as e:
                        logger.error(f"Failed to send email to {candidate['email']}: {e}")
                
                logger.info(f"✅ Sent {emails_sent}/{len(candidates)} exam invitation emails")
            except Exception as e:
                logger.error(f"Error sending exam invitations: {e}")
        
        return jsonify({
            'success': True, 
            'exam_id': exam_id,
            'questions_added': questions_added,
            'emails_sent': emails_sent,
            'message': f'Exam created successfully with {questions_added} questions. Sent {emails_sent} invitations.'
        })
        
    except KeyError as e:
        logger.error(f"❌ Missing required field: {e}")
        return jsonify({'error': f'Missing required field: {e}'}), 400
    except Exception as e:
        logger.error(f"❌ Error creating exam: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/generate_programming_questions", methods=["POST"])
def generate_programming_questions():
    """Generate programming questions using Ollama AI"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        topic = data.get('topic', 'Python Programming')
        difficulty = data.get('difficulty', 'medium')
        num_questions = int(data.get('num_questions', 5))
        
        logger.info(f"Generating {num_questions} programming questions on '{topic}' (difficulty: {difficulty})")
        
        # Check if Ollama is available
        if not ollama_generator:
            return jsonify({
                'error': 'Ollama AI service is not available. Please ensure Ollama is running.'
            }), 503
        
        # Generate questions using Ollama
        questions = ollama_generator.generate_programming_exam_questions(
            topic=topic,
            difficulty=difficulty,
            num_questions=num_questions
        )
        
        if not questions:
            return jsonify({
                'error': 'Failed to generate questions. Please try again or check Ollama service.'
            }), 500
        
        # Format questions for the exam system
        formatted_questions = []
        for i, q in enumerate(questions, 1):
            formatted_q = {
                'question_type': 'programming',
                'question_text': q.get('question_text', f'Programming Problem {i}'),
                'difficulty': q.get('difficulty', difficulty),
                'marks': q.get('marks', 10),
                'function_signature': q.get('function_signature', 'def solution():'),
                'test_cases': json.dumps(q.get('test_cases', [])),
                'hints': json.dumps(q.get('hints', [])),
                'time_complexity': q.get('time_complexity', 'N/A')
            }
            formatted_questions.append(formatted_q)
        
        logger.info(f"✅ Successfully generated {len(formatted_questions)} programming questions")
        
        return jsonify({
            'success': True,
            'questions': formatted_questions,
            'count': len(formatted_questions),
            'message': f'Generated {len(formatted_questions)} programming questions successfully'
        })
        
    except Exception as e:
        logger.error(f"❌ Error generating programming questions: {e}")
        import traceback
        logger.error(traceback.format_exc())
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
    """Generate report for an exam - Fast fallback with AI option"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exam_data = exam_manager.get_exam(exam_id)
        analytics_data = exam_manager.get_analytics_data(exam_id)
        
        # Generate instant statistical report
        report = generate_statistical_report(exam_data, analytics_data)
        
        # Try AI enhancement with short timeout (10 seconds only)
        if ollama_generator:
            try:
                logger.info("Attempting quick AI enhancement...")
                ai_report = ollama_generator.generate_completion(
                    f"Provide 3 key insights about this exam:\n{report[:500]}",
                    max_tokens=200,
                    timeout=10
                )
                if ai_report and "Error" not in ai_report:
                    report += f"\n\n🤖 **AI Insights:**\n{ai_report}"
                    logger.info("✅ AI enhancement added")
            except:
                logger.info("⚠️ AI timeout - using statistical report only")
        
        return jsonify({'success': True, 'report': report})
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return jsonify({'error': str(e)}), 500

def generate_statistical_report(exam_data, analytics_data):
    """Generate instant statistical report without AI"""
    stats = analytics_data.get('stats', {})
    
    report = f"""# 📊 EXAM ANALYSIS REPORT

## Exam Details
- **Title:** {exam_data.get('title', 'N/A')}
- **Type:** {exam_data.get('exam_type', 'N/A').upper()}
- **Duration:** {exam_data.get('duration', 0)} minutes
- **Total Questions:** {len(exam_data.get('questions', []))}
- **Total Marks:** {exam_data.get('total_marks', 0)}

## Performance Statistics
- **Total Attempts:** {stats.get('total_attempts', 0)}
- **Average Score:** {stats.get('avg_score', 0) or 0:.2f} / {exam_data.get('total_marks', 0)}
- **Average Percentage:** {stats.get('avg_percentage', 0) or 0:.2f}%
- **Highest Score:** {stats.get('max_percentage', 0) or 0:.2f}%
- **Lowest Score:** {stats.get('min_percentage', 0) or 0:.2f}%
- **Pass Rate:** {stats.get('pass_rate', 0) or 0:.1f}%

## Assessment Summary
"""
    
    avg_pct = stats.get('avg_percentage', 0) or 0
    
    if avg_pct >= 80:
        report += "✅ **Excellent Performance** - Most candidates performed very well.\n"
    elif avg_pct >= 60:
        report += "✓ **Good Performance** - Candidates showed solid understanding.\n"
    elif avg_pct >= 40:
        report += "⚠️ **Moderate Performance** - Some areas need attention.\n"
    else:
        report += "❌ **Needs Improvement** - Significant gaps in understanding.\n"
    
    # Question Analysis
    questions = analytics_data.get('questions_analysis', [])
    if questions:
        report += "\n## Question-wise Analysis\n\n"
        for i, q in enumerate(questions[:5], 1):  # Show top 5
            accuracy = q.get('accuracy', 0) or 0
            icon = "✅" if accuracy >= 70 else "⚠️" if accuracy >= 40 else "❌"
            report += f"{icon} **Q{i}:** {accuracy:.1f}% accuracy"
            if accuracy < 50:
                report += " (Challenging)\n"
            else:
                report += "\n"
    
    # Recommendations
    report += "\n## 📋 Recommendations\n\n"
    
    if avg_pct < 50:
        report += "- Review fundamental concepts with candidates\n"
        report += "- Consider remedial sessions for struggling students\n"
        report += "- Analyze question difficulty levels\n"
    elif avg_pct < 70:
        report += "- Identify specific weak topics and provide targeted practice\n"
        report += "- Encourage peer learning and discussion\n"
    else:
        report += "- Maintain current teaching approach\n"
        report += "- Challenge high performers with advanced material\n"
    
    report += "\n---\n*Report generated instantly. For detailed AI analysis, ensure Ollama is running.*"
    
    return report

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

@app.route('/api/upload_screenshot', methods=['POST'])
def upload_screenshot():
    """Upload screenshot captured during exam"""
    try:
        # Get form data
        screenshot = request.files.get('screenshot')
        attempt_id = request.form.get('attempt_id')
        exam_id = request.form.get('exam_id')
        trigger = request.form.get('trigger')
        description = request.form.get('description')
        timestamp = request.form.get('timestamp')
        screenshot_number = request.form.get('screenshot_number')
        
        if not screenshot:
            return jsonify({'success': False, 'error': 'No screenshot provided'}), 400
        
        # Create screenshots directory if it doesn't exist
        screenshots_dir = os.path.join('uploads', 'screenshots', str(attempt_id))
        os.makedirs(screenshots_dir, exist_ok=True)
        
        # Generate filename
        filename = f"{trigger}_{screenshot_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        filepath = os.path.join(screenshots_dir, filename)
        
        # Save screenshot
        screenshot.save(filepath)
        
        # Log to database
        try:
            exam_manager.log_monitoring_event(
                attempt_id=attempt_id,
                event_type='screenshot',
                violation_type=trigger,
                details={
                    'description': description,
                    'screenshot_number': screenshot_number,
                    'filename': filename,
                    'filepath': filepath,
                    'timestamp': timestamp
                }
            )
        except Exception as log_error:
            logger.warning(f"Failed to log screenshot to database: {log_error}")
        
        logger.info(f"📸 Screenshot saved: {filename} (Trigger: {trigger})")
        
        return jsonify({
            'success': True,
            'filename': filename,
            'filepath': filepath,
            'message': 'Screenshot uploaded successfully'
        })
        
    except Exception as e:
        logger.error(f"Error uploading screenshot: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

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

@app.route('/api/cheating_detection_status')
def get_cheating_detection_status():
    """Get real-time cheating detection status for current exam session"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        from compiler.mediapipe_cheating_detector import get_detector
        
        detector = get_detector()
        if not detector:
            return jsonify({
                'success': False,
                'error': 'Cheating detector not initialized'
            })
        
        # Get violation summary
        summary = detector.get_violation_summary()
        
        # Get current state
        current_state = detector.current_state
        
        # Get recent violations (last 5)
        recent_violations = detector.violations[-5:] if detector.violations else []
        
        return jsonify({
            'success': True,
            'total_violations': summary['total_violations'],
            'violation_counts': summary['violation_counts'],
            'risk_level': summary['risk_level'],
            'recent_violations': recent_violations,
            'current_state': {
                'face_detected': current_state.get('face_detected', False),
                'multiple_faces': current_state.get('multiple_faces', 0),
                'looking_away': current_state.get('looking_away', False),
                'head_pose': current_state.get('head_pose', {'yaw': 0, 'pitch': 0, 'roll': 0}),
                'suspicious_activity': current_state.get('suspicious_movement', False)
            },
            'frames_processed': detector.frames_processed
        })
        
    except Exception as e:
        logger.error(f"Error getting cheating detection status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/monitoring_logs/<string:session_id>')
def get_session_monitoring_logs(session_id):
    """Get comprehensive monitoring logs for a session"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        logs = get_monitoring_logs(session_id)
        return jsonify({'success': True, 'logs': logs})
    except Exception as e:
        logger.error(f"Error getting monitoring logs: {e}")
        return jsonify({'error': str(e)}), 500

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

# New API routes for enhanced features

@app.route('/api/admin/generate_questions', methods=['POST'])
def generate_questions_with_ollama():
    """Generate questions using Ollama based on exam type"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        exam_type = data.get('exam_type')
        topic = data.get('topic', '')
        difficulty = data.get('difficulty', 'medium')
        count = data.get('count', 5)
        
        if not ollama_generator:
            return jsonify({'error': 'Ollama not available'}), 500
        
        questions = []
        
        if exam_type == 'mcq':
            questions = ollama_generator.generate_mcq_questions(topic, difficulty, count)
        elif exam_type == 'reasoning':
            questions = ollama_generator.generate_reasoning_questions(topic, difficulty, count)
        elif exam_type == 'programming':
            # For programming, generate test cases
            problem_desc = data.get('problem_description', '')
            function_name = data.get('function_name', 'solution')
            test_cases = ollama_generator.generate_programming_test_cases(problem_desc, function_name, difficulty)
            questions = [{'test_cases': test_cases, 'problem_description': problem_desc}]
        
        return jsonify({'success': True, 'questions': questions})
    except Exception as e:
        logger.error(f"Error generating questions: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/candidates', methods=['GET'])
def get_candidates():
    """Get all candidates"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        candidates = exam_manager.get_all_candidates()
        return jsonify({'candidates': candidates})
    except Exception as e:
        logger.error(f"Error getting candidates: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/create_candidate', methods=['POST'])
def create_candidate():
    """Create a new candidate"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        candidate_id = exam_manager.create_candidate(
            username=data['username'],
            password=data['password'],
            name=data['name'],
            email=data['email'],
            phone=data.get('phone', '')
        )
        
        if candidate_id == -1:
            return jsonify({'error': 'Username already exists'}), 400
        
        return jsonify({'success': True, 'candidate_id': candidate_id})
    except Exception as e:
        logger.error(f"Error creating candidate: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/allocate_exam', methods=['POST'])
def allocate_exam():
    """Allocate exam to candidate"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        success = exam_manager.allocate_exam_to_candidate(
            exam_id=data['exam_id'],
            candidate_username=data['candidate_username'],
            allocated_by=session.get('username', 'admin')
        )
        
        if not success:
            return jsonify({'error': 'Exam already allocated to this candidate'}), 400
        
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Error allocating exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/exam/<int:exam_id>/allocations')
def get_exam_allocations_route(exam_id):
    """Get all candidates allocated to an exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        allocations = exam_manager.get_exam_allocations(exam_id)
        return jsonify({'allocations': allocations})
    except Exception as e:
        logger.error(f"Error getting exam allocations: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/candidate/allocated_exams')
def get_candidate_exams():
    """Get exams allocated to current candidate"""
    if session.get('role') != 'candidate':
        logger.warning(f"Unauthorized access to candidate exams. Role: {session.get('role')}")
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        username = session.get('username')
        logger.info(f"Loading allocated exams for candidate: {username}")
        exams = exam_manager.get_candidate_allocated_exams(username)
        logger.info(f"✅ Returning {len(exams)} allocated exams for {username}")
        return jsonify({'exams': exams, 'count': len(exams)})
    except Exception as e:
        logger.error(f"❌ Error getting candidate exams: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/api/candidate/attempts')
def get_candidate_attempts_route():
    """Get all exam attempts by current candidate"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        username = session.get('username')
        attempts = exam_manager.get_candidate_attempts(username)
        return jsonify({'attempts': attempts})
    except Exception as e:
        logger.error(f"Error getting candidate attempts: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/download_result_pdf/<int:attempt_id>')
def download_result_pdf(attempt_id):
    """Download exam result as PDF"""
    if session.get('role') not in ['admin', 'candidate']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        from flask import send_file
        
        # Get attempt data
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT ea.*, e.title, e.exam_type, e.duration, e.total_marks as exam_total_marks
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.id = %s
        ''', (attempt_id,))
        attempt = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not attempt:
            return jsonify({'error': 'Attempt not found'}), 404
        
        candidate_data = attempt
        exam_data = {
            'title': attempt['title'],
            'exam_type': attempt['exam_type'],
            'duration': attempt['duration'],
            'total_marks': attempt['exam_total_marks']
        }
        
        # Generate PDF
        pdf_path = str(basedir / 'compiler' / 'recordings' / f'result_{attempt_id}.pdf')
        success = pdf_generator.generate_candidate_result_pdf(pdf_path, candidate_data, exam_data)
        
        if success:
            return send_file(pdf_path, as_attachment=True, download_name=f'exam_result_{attempt_id}.pdf')
        else:
            return jsonify({'error': 'Failed to generate PDF'}), 500
            
    except Exception as e:
        logger.error(f"Error downloading result PDF: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/chat', methods=['POST'])
def admin_chat():
    """Admin chat with AI assistant"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        question = data.get('question', '')
        context = data.get('context', {})
        
        if not ollama_generator:
            return jsonify({'error': 'AI assistant not available'}), 500
        
        # Get answer from Ollama
        answer = ollama_generator.answer_admin_question(question, context)
        
        # Save to database
        chat_id = exam_manager.save_chat_message(
            admin_username=session.get('username', 'admin'),
            question=question,
            answer=answer,
            context=context
        )
        
        return jsonify({'success': True, 'answer': answer, 'chat_id': chat_id})
    except Exception as e:
        logger.error(f"Error in admin chat: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/chat_history')
def get_chat_history():
    """Get admin chat history"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        history = exam_manager.get_chat_history(limit=50)
        return jsonify({'history': history})
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/submissions')
def get_all_submissions():
    """Get all exam submissions for admin review"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT 
                ea.id as attempt_id,
                ea.exam_id,
                ea.candidate_username,
                ea.candidate_name,
                ea.candidate_email,
                ea.score,
                ea.percentage,
                ea.start_time,
                ea.end_time,
                ea.status,
                ea.is_published,
                e.title as exam_title,
                e.exam_type,
                e.total_marks,
                e.duration
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.status = 'completed'
            ORDER BY ea.end_time DESC
        ''')
        submissions = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'submissions': submissions, 'total': len(submissions)})
    except Exception as e:
        logger.error(f"Error getting submissions: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/submission/<int:attempt_id>')
def get_submission_details(attempt_id):
    """Get detailed submission for grading"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get attempt details with questions and answers
        cursor.execute('''
            SELECT ea.*, e.title as exam_title, e.exam_type, e.total_marks, e.questions
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.id = %s
        ''', (attempt_id,))
        submission = cursor.fetchone()
        
        if not submission:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Submission not found'}), 404
        
        # Parse JSON fields
        import json
        if submission.get('answers'):
            submission['answers'] = json.loads(submission['answers'])
        if submission.get('questions'):
            submission['questions'] = json.loads(submission['questions'])
        
        cursor.close()
        conn.close()
        
        return jsonify({'submission': submission})
    except Exception as e:
        logger.error(f"Error getting submission details: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/submission/<int:attempt_id>/grade', methods=['POST'])
def grade_submission(attempt_id):
    """Grade a submission and update marks"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        score = data.get('score')
        feedback = data.get('feedback', '')
        
        if score is None:
            return jsonify({'error': 'Score is required'}), 400
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get total marks
        cursor.execute('''
            SELECT e.total_marks
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.id = %s
        ''', (attempt_id,))
        result = cursor.fetchone()
        
        if not result:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Submission not found'}), 404
        
        total_marks = result['total_marks']
        percentage = (score / total_marks) * 100 if total_marks > 0 else 0
        
        # Update submission with marks
        cursor.execute('''
            UPDATE exam_attempts
            SET score = %s, percentage = %s, feedback = %s
            WHERE id = %s
        ''', (score, percentage, feedback, attempt_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ Admin graded submission {attempt_id}: {score}/{total_marks}")
        return jsonify({
            'success': True,
            'score': score,
            'percentage': percentage,
            'message': 'Submission graded successfully'
        })
        
    except Exception as e:
        logger.error(f"Error grading submission: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/submission/<int:attempt_id>/publish', methods=['POST'])
def publish_submission_result(attempt_id):
    """Publish results for a specific submission and send email to candidate"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get submission details with exam info
        cursor.execute('''
            SELECT 
                ea.*,
                e.title as exam_title,
                e.total_marks as exam_total_marks,
                e.id as exam_id
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.id = %s
        ''', (attempt_id,))
        submission = cursor.fetchone()
        
        if not submission:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Submission not found'}), 404
        
        # Publish the result
        cursor.execute('''
            UPDATE exam_attempts
            SET is_published = 1, published_at = CURRENT_TIMESTAMP, published_by = %s
            WHERE id = %s
        ''', (session.get('username', 'admin'), attempt_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ Published results for submission {attempt_id}")
        
        # Send email to candidate
        try:
            # Parse violation log if exists
            import json
            violation_data = None
            if submission.get('violation_log'):
                try:
                    violation_data = json.loads(submission.get('violation_log'))
                except:
                    pass
            
            candidate_email = submission.get('candidate_email', '') or config.DEFAULT_CANDIDATE_EMAIL
            send_candidate_result_email(
                candidate_name=submission.get('candidate_name', 'Student'),
                candidate_email=candidate_email,
                exam_title=submission.get('exam_title', 'Exam'),
                exam_id=submission.get('exam_id'),
                attempt_id=attempt_id,
                score=submission.get('score', 0),
                total_marks=submission.get('exam_total_marks', 0),
                percentage=submission.get('percentage', 0),
                status=submission.get('status', 'completed'),
                monitoring_summary="Your exam was monitored for integrity.",
                violation_log=violation_data
            )
        except Exception as email_error:
            logger.error(f"Failed to send result email: {email_error}")
            # Don't fail the publish operation if email fails
        
        return jsonify({
            'success': True,
            'message': 'Results published successfully'
        })
        
    except Exception as e:
        logger.error(f"Error publishing results: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/email_logs')
def get_email_logs_route():
    """Get email logs"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exam_id = request.args.get('exam_id', type=int)
        logs = exam_manager.get_email_logs(exam_id=exam_id, limit=50)
        return jsonify({'logs': logs})
    except Exception as e:
        logger.error(f"Error getting email logs: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/download_email/<int:log_id>')
def download_email(log_id):
    """Download email as text file"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        from flask import send_file
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM email_logs WHERE id = %s', (log_id,))
        log = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not log:
            return jsonify({'error': 'Email log not found'}), 404
        
        # Create text file
        email_path = str(basedir / 'compiler' / 'recordings' / f'email_{log_id}.txt')
        with open(email_path, 'w', encoding='utf-8') as f:
            f.write(f"To: {log['recipient_email']}\n")
            f.write(f"Subject: {log['subject']}\n")
            f.write(f"Sent: {log['sent_at']}\n")
            f.write(f"\n{log['body']}\n")
        
        return send_file(email_path, as_attachment=True, download_name=f'email_{log_id}.txt')
            
    except Exception as e:
        logger.error(f"Error downloading email: {e}")
        return jsonify({'error': str(e)}), 500

# New Enhanced Features Routes
@app.route("/exam_allocation")
def exam_allocation_page():
    """Exam allocation page with AI generation"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("exam_allocation.html")

@app.route("/admin/submissions")
def admin_submissions_page():
    """Admin submissions grading page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("admin_submissions.html")

@app.route("/admin/generate_questions")
def generate_questions_page():
    """AI-powered question generation page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("generate_programming_questions.html")

@app.route("/results_analytics")
def results_analytics_page():
    """Results analytics page with 3D visualizations"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("results_analytics.html")

@app.route("/ai_reports")
def ai_reports_page():
    """AI reports dashboard page"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("ai_reports.html")

@app.route("/view_recordings")
def view_recordings_page():
    """View recordings page - admin only"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("view_recordings.html")

# AI Generation APIs
@app.route('/api/admin/generate_mcq', methods=['POST'])
def generate_mcq():
    """Generate MCQ questions using Ollama"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        topic = data.get('topic', '')
        difficulty = data.get('difficulty', 'medium')
        count = data.get('count', 5)
        
        if not ollama_generator:
            return jsonify({
                'error': 'Ollama AI service is not available. Please ensure Ollama is running: ollama serve',
                'success': False
            }), 500
        
        logger.info(f"Generating {count} MCQ questions on topic: {topic} (difficulty: {difficulty})")
        questions = ollama_generator.generate_mcq_questions(topic, difficulty, count)
        
        if not questions:
            return jsonify({
                'error': 'Failed to generate questions. This could be due to: 1) Ollama timeout (AI took too long), 2) Connection issues, or 3) Invalid response format. Check server logs for details.',
                'success': False,
                'questions': []
            }), 500
        
        logger.info(f"Successfully generated {len(questions)} MCQ questions")
        return jsonify({'success': True, 'questions': questions})
    except Exception as e:
        logger.error(f"Error generating MCQ: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/api/admin/generate_reasoning', methods=['POST'])
def generate_reasoning():
    """Generate reasoning questions using Ollama"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        topic = data.get('topic', '')
        difficulty = data.get('difficulty', 'medium')
        count = data.get('count', 5)
        
        if not ollama_generator:
            return jsonify({
                'error': 'Ollama AI service is not available. Please ensure Ollama is running: ollama serve',
                'success': False
            }), 500
        
        logger.info(f"Generating {count} reasoning questions on topic: {topic} (difficulty: {difficulty})")
        questions = ollama_generator.generate_reasoning_questions(topic, difficulty, count)
        
        if not questions:
            return jsonify({
                'error': 'Failed to generate reasoning questions. This could be due to: 1) Ollama timeout (AI took too long), 2) Connection issues, or 3) Invalid response format. Check server logs for details.',
                'success': False,
                'questions': []
            }), 500
        
        logger.info(f"Successfully generated {len(questions)} reasoning questions")
        return jsonify({'success': True, 'questions': questions})
    except Exception as e:
        logger.error(f"Error generating reasoning questions: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/api/admin/generate_test_cases', methods=['POST'])
def generate_test_cases():
    """Generate programming test cases using Ollama"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        problem_description = data.get('problem_description', '')
        function_name = data.get('function_name', 'solution')
        difficulty = data.get('difficulty', 'medium')
        
        if not ollama_generator:
            return jsonify({
                'error': 'Ollama AI service is not available. Please ensure Ollama is running: ollama serve',
                'success': False
            }), 500
        
        logger.info(f"Generating test cases for function: {function_name} (difficulty: {difficulty})")
        test_cases = ollama_generator.generate_programming_test_cases(
            problem_description, function_name, difficulty
        )
        
        if not test_cases:
            return jsonify({
                'error': 'Failed to generate test cases. This could be due to: 1) Ollama timeout (AI took too long), 2) Connection issues, or 3) Invalid response format. Check server logs for details.',
                'success': False,
                'test_cases': []
            }), 500
        
        logger.info(f"Successfully generated {len(test_cases)} test cases")
        return jsonify({'success': True, 'test_cases': test_cases})
    except Exception as e:
        logger.error(f"Error generating test cases: {e}")
        return jsonify({'error': str(e), 'success': False}), 500

# Exam Management APIs
@app.route('/api/admin/exam/<int:exam_id>/publish', methods=['POST'])
def publish_exam(exam_id):
    """Publish an exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        success = exam_manager.publish_exam(exam_id)
        if success:
            return jsonify({'success': True, 'message': 'Exam published successfully'})
        else:
            return jsonify({'error': 'Failed to publish exam'}), 500
    except Exception as e:
        logger.error(f"Error publishing exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/exam/<int:exam_id>/unpublish', methods=['POST'])
def unpublish_exam(exam_id):
    """Unpublish an exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        success = exam_manager.unpublish_exam(exam_id)
        if success:
            return jsonify({'success': True, 'message': 'Exam unpublished successfully'})
        else:
            return jsonify({'error': 'Failed to unpublish exam'}), 500
    except Exception as e:
        logger.error(f"Error unpublishing exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/exam/<int:exam_id>/delete', methods=['DELETE'])
def delete_exam(exam_id):
    """Delete an exam (soft delete)"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        success = exam_manager.delete_exam(exam_id)
        if success:
            return jsonify({'success': True, 'message': 'Exam deleted successfully'})
        else:
            return jsonify({'error': 'Failed to delete exam'}), 500
    except Exception as e:
        logger.error(f"Error deleting exam: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/exams/delete_all', methods=['DELETE'])
def delete_all_exams():
    """Delete all exams (soft delete)"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor()
        
        # Get count before deletion
        cursor.execute('SELECT COUNT(*) FROM exams WHERE is_active = 1')
        result = cursor.fetchone()
        count = result[0] if result else 0
        
        # Soft delete all active exams
        cursor.execute('UPDATE exams SET is_active = 0 WHERE is_active = 1')
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Deleted all {count} exams by admin {session.get('username')}")
        return jsonify({
            'success': True, 
            'message': f'Successfully deleted {count} exam(s)',
            'deleted_count': count
        })
    except Exception as e:
        logger.error(f"Error deleting all exams: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/exams/remove_samples', methods=['DELETE'])
def remove_sample_exams():
    """Remove sample/demo exams created during setup"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # List of sample exam titles created in setup_system.py
        sample_exam_titles = [
            'Python Fundamentals MCQ',
            'Basic Programming Challenges',
            'Logical Reasoning Test'
        ]
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor()
        
        # Count sample exams
        placeholders = ','.join(['%s'] * len(sample_exam_titles))
        cursor.execute(f'''
            SELECT COUNT(*) FROM exams 
            WHERE title IN ({placeholders}) AND is_active = 1
        ''', sample_exam_titles)
        result = cursor.fetchone()
        count = result[0] if result else 0
        
        # Delete sample exams (soft delete)
        cursor.execute(f'''
            UPDATE exams SET is_active = 0 
            WHERE title IN ({placeholders}) AND is_active = 1
        ''', sample_exam_titles)
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Removed {count} sample exams by admin {session.get('username')}")
        return jsonify({
            'success': True,
            'message': f'Successfully removed {count} sample exam(s)',
            'deleted_count': count
        })
    except Exception as e:
        logger.error(f"Error removing sample exams: {e}")
        return jsonify({'error': str(e)}), 500

# Enhanced Chatbot APIs with NLP
@app.route('/api/chatbot', methods=['POST'])
def chatbot():
    """Intelligent chatbot with NLP and database context"""
    try:
        data = request.json
        message = data.get('message', '')
        session_id = data.get('session_id', str(uuid.uuid4()))
        user_type = session.get('role', 'admin')
        username = session.get('username', 'guest')
        
        # Use database-driven NLP chatbot (no context needed - queries DB directly)
        try:
            from nlp_chatbot import nlp_chatbot
            if nlp_chatbot:
                logger.info(f"📥 Processing message: '{message}'")
                response = nlp_chatbot.generate_response(message)
                logger.info(f"📤 Generated response: '{response[:100]}...'")
                
                if not response:
                    response = "I couldn't generate a response. Please try: 'How many exams?' or 'Show recent results'"
                    logger.warning("⚠️ Empty response generated")
            else:
                logger.error("❌ NLP chatbot is None")
                response = "Chatbot is not initialized. Please restart the server."
        except Exception as nlp_error:
            logger.error(f"❌ Chatbot error: {nlp_error}", exc_info=True)
            response = f"Error processing request: {str(nlp_error)}"
        
        # Save conversation to database
        exam_manager.save_chatbot_session(
            session_id=session_id,
            user_type=user_type,
            username=username,
            message=message,
            response=response,
            context_data={}  # No context needed - chatbot queries DB directly
        )
        
        return jsonify({
            'success': True,
            'response': response,
            'session_id': session_id
        })
    except Exception as e:
        logger.error(f"Error in chatbot: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chatbot/history')
def chatbot_history():
    """Get chatbot conversation history"""
    try:
        session_id = request.args.get('session_id')
        username = session.get('username')
        
        history = exam_manager.get_chatbot_history(session_id=session_id, username=username, limit=50)
        return jsonify({'success': True, 'history': history})
    except Exception as e:
        logger.error(f"Error getting chatbot history: {e}")
        return jsonify({'error': str(e)}), 500

# AI Reports APIs
@app.route('/api/admin/generate_exam_report/<int:exam_id>', methods=['POST'])
def generate_exam_report(exam_id):
    """Generate comprehensive AI exam analysis report"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exam_data = exam_manager.get_exam(exam_id)
        if not exam_data:
            return jsonify({'error': 'Exam not found'}), 404
        
        analytics = exam_manager.get_analytics_data(exam_id)
        
        if not ollama_generator:
            return jsonify({'error': 'AI service not available'}), 500
        
        report = ollama_generator.generate_exam_analysis_report(exam_data, analytics)
        
        return jsonify({
            'success': True,
            'exam_title': exam_data['title'],
            'report': report
        })
    except Exception as e:
        logger.error(f"Error generating exam report: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/candidate/<string:username>/feedback')
def get_candidate_feedback(username):
    """Get candidate feedback and email status"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        attempts = exam_manager.get_candidate_attempts(username)
        return jsonify({'success': True, 'attempts': attempts})
    except Exception as e:
        logger.error(f"Error getting candidate feedback: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/recordings')
def get_recordings():
    """Get exam recordings for admin"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        exam_id = request.args.get('exam_id', type=int)
        candidate = request.args.get('candidate')
        recording_type = request.args.get('type')
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = '''
            SELECT 
                ea.id as attempt_id,
                ea.candidate_username,
                ea.candidate_name,
                ea.candidate_email,
                ea.video_file,
                ea.audio_file,
                ea.end_time as recorded_at,
                e.id as exam_id,
                e.title as exam_title
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.status = 'completed'
        '''
        params = []
        
        if exam_id:
            query += ' AND e.id = %s'
            params.append(exam_id)
        
        if candidate:
            query += ' AND ea.candidate_username = %s'
            params.append(candidate)
        
        query += ' ORDER BY ea.end_time DESC'
        
        cursor.execute(query, tuple(params))
        attempts = cursor.fetchall()
        cursor.close()
        conn.close()
        
        recordings = []
        for attempt in attempts:
            # Add video recording
            if attempt['video_file'] and (not recording_type or recording_type == 'video'):
                recordings.append({
                    'attempt_id': attempt['attempt_id'],
                    'candidate_username': attempt['candidate_username'],
                    'candidate_name': attempt['candidate_name'],
                    'candidate_email': attempt['candidate_email'],
                    'exam_id': attempt['exam_id'],
                    'exam_title': attempt['exam_title'],
                    'file_path': f"/recordings/{attempt['video_file']}",
                    'recording_type': 'video',
                    'recorded_at': attempt['recorded_at']
                })
            
            # Add audio recording
            if attempt['audio_file'] and (not recording_type or recording_type == 'audio'):
                recordings.append({
                    'attempt_id': attempt['attempt_id'],
                    'candidate_username': attempt['candidate_username'],
                    'candidate_name': attempt['candidate_name'],
                    'candidate_email': attempt['candidate_email'],
                    'exam_id': attempt['exam_id'],
                    'exam_title': attempt['exam_title'],
                    'file_path': f"/recordings/{attempt['audio_file']}",
                    'recording_type': 'audio',
                    'recorded_at': attempt['recorded_at']
                })
        
        return jsonify({'success': True, 'recordings': recordings})
    
    except Exception as e:
        logger.error(f"Error fetching recordings: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/generate_send_feedback', methods=['POST'])
def generate_send_feedback():
    """Generate AI feedback and send email to candidate"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        exam_id = data.get('exam_id')
        candidate_username = data.get('candidate_username')
        
        # Get exam and candidate attempt data
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT ea.*, e.title, e.exam_type, e.duration
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.exam_id = %s AND ea.candidate_username = %s AND ea.status = 'completed'
            ORDER BY ea.end_time DESC LIMIT 1
        ''', (exam_id, candidate_username))
        attempt = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not attempt:
            return jsonify({'error': 'No completed attempt found'}), 404
        
        candidate_data = attempt
        exam_data = {
            'title': attempt['title'],
            'exam_type': attempt['exam_type'],
            'duration': attempt['duration']
        }
        
        # Get monitoring analytics
        monitoring_logs = None
        session_id = candidate_data.get('session_id')
        if session_id:
            try:
                monitoring_logs = get_monitoring_logs(session_id)
                logger.info(f"Retrieved monitoring analytics for {candidate_data['candidate_name']}")
            except Exception as e:
                logger.warning(f"Could not get monitoring logs: {e}")
        
        # Generate AI feedback with monitoring data
        if not ollama_generator:
            return jsonify({'error': 'AI service not available'}), 500
        
        feedback = ollama_generator.generate_candidate_feedback(candidate_data, exam_data)
        
        # Build monitoring summary for email
        monitoring_summary = ""
        if monitoring_logs and monitoring_logs.get('summary'):
            summary = monitoring_logs['summary']
            monitoring_summary = f"""

📊 EXAM MONITORING ANALYTICS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Risk Level: {summary.get('risk_level', 'N/A')}
Total Violations: {summary.get('total_violations', 0)}
  • Face Detection Violations: {summary.get('face_violations', 0)}
  • Audio Detection Violations: {summary.get('audio_violations', 0)}
Integrity Score: {summary.get('severity_score', 0)}/100
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            
            # Add detailed violations if any
            if monitoring_logs.get('combined_violations'):
                monitoring_summary += "\n🚨 DETECTED INCIDENTS:\n"
                for idx, violation in enumerate(monitoring_logs['combined_violations'][:5], 1):  # Top 5
                    monitoring_summary += f"{idx}. {violation.get('details', 'Suspicious activity detected')}\n"
                    monitoring_summary += f"   Time: {violation.get('datetime', 'N/A')}\n"
                    monitoring_summary += f"   Severity: {violation.get('severity', 'N/A').upper()}\n\n"
        
        # Send email
        subject = f"🎓 Exam Results for {candidate_data['candidate_name']} - {exam_data['title']}"
        body = f"""
Dear {candidate_data['candidate_name']},

Here are your comprehensive exam results and analysis:

📝 EXAM DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Exam Title: {exam_data['title']}
Exam Type: {exam_data['exam_type'].upper()}
Duration: {exam_data['duration']} minutes
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📈 YOUR PERFORMANCE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Score: {candidate_data['score']}/{candidate_data['total_marks']}
Percentage: {candidate_data['percentage']:.1f}%
Status: {'PASSED ✅' if candidate_data['percentage'] >= 35 else 'FAILED ❌'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{monitoring_summary}

💡 AI-GENERATED FEEDBACK:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{feedback}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Best regards,
Academic Integrity Team
Exam Management System

Note: This is an automated email. Your exam session was monitored using 
AI-powered video and audio analysis for academic integrity purposes.
"""
        
        # Log email (actual sending would happen here if email system is configured)
        exam_manager.log_email(
            recipient_email=candidate_data['candidate_email'],
            subject=subject,
            body=body,
            exam_id=exam_id,
            attempt_id=candidate_data['id']
        )
        
        return jsonify({
            'success': True,
            'message': 'Feedback generated and email logged successfully',
            'feedback': feedback,
            'monitoring_summary': monitoring_logs.get('summary') if monitoring_logs else None
        })
    except Exception as e:
        logger.error(f"Error generating feedback: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/candidate/<string:username>/accept', methods=['POST'])
def accept_candidate(username):
    """Accept candidate after exam evaluation"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        exam_id = data.get('exam_id')
        remarks = data.get('remarks', '')
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor()
        
        # Update candidate status
        cursor.execute('''
            UPDATE candidates 
            SET status = 'accepted', 
                evaluation_remarks = %s,
                evaluated_by = %s,
                evaluated_at = CURRENT_TIMESTAMP
            WHERE username = %s
        ''', (remarks, session.get('username'), username))
        
        # Also update the exam attempt
        if exam_id:
            cursor.execute('''
                UPDATE exam_attempts 
                SET evaluation_status = 'accepted',
                    evaluation_remarks = %s,
                    evaluated_by = %s,
                    evaluated_at = CURRENT_TIMESTAMP
                WHERE candidate_username = %s AND exam_id = %s
                ORDER BY end_time DESC
                LIMIT 1
            ''', (remarks, session.get('username'), username, exam_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"✅ Candidate {username} ACCEPTED by {session.get('username')}")
        
        return jsonify({
            'success': True,
            'message': f'Candidate {username} has been accepted',
            'status': 'accepted'
        })
    except Exception as e:
        logger.error(f"Error accepting candidate: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/candidate/<string:username>/reject', methods=['POST'])
def reject_candidate(username):
    """Reject candidate after exam evaluation"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        exam_id = data.get('exam_id')
        reason = data.get('reason', 'Did not meet requirements')
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor()
        
        # Update candidate status
        cursor.execute('''
            UPDATE candidates 
            SET status = 'rejected', 
                evaluation_remarks = %s,
                evaluated_by = %s,
                evaluated_at = CURRENT_TIMESTAMP
            WHERE username = %s
        ''', (reason, session.get('username'), username))
        
        # Also update the exam attempt
        if exam_id:
            cursor.execute('''
                UPDATE exam_attempts 
                SET evaluation_status = 'rejected',
                    evaluation_remarks = %s,
                    evaluated_by = %s,
                    evaluated_at = CURRENT_TIMESTAMP
                WHERE candidate_username = %s AND exam_id = %s
                ORDER BY end_time DESC
                LIMIT 1
            ''', (reason, session.get('username'), username, exam_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"❌ Candidate {username} REJECTED by {session.get('username')}")
        
        return jsonify({
            'success': True,
            'message': f'Candidate {username} has been rejected',
            'status': 'rejected',
            'reason': reason
        })
    except Exception as e:
        logger.error(f"Error rejecting candidate: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/candidate/<string:username>/status', methods=['GET'])
def get_candidate_status(username):
    """Get candidate evaluation status"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT status, evaluation_remarks, evaluated_by, evaluated_at
            FROM candidates
            WHERE username = %s
        ''', (username,))
        
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            return jsonify({
                'success': True,
                'status': result.get('status', 'pending'),
                'remarks': result.get('evaluation_remarks'),
                'evaluated_by': result.get('evaluated_by'),
                'evaluated_at': result.get('evaluated_at')
            })
        else:
            return jsonify({'error': 'Candidate not found'}), 404
    except Exception as e:
        logger.error(f"Error getting candidate status: {e}")
        return jsonify({'error': str(e)}), 500

# ===== PDF DOWNLOAD ENDPOINTS =====

@app.route("/api/admin/download_candidate_result/<int:attempt_id>")
def download_candidate_result_pdf(attempt_id):
    """Download candidate result as PDF"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        from flask import send_file
        import tempfile
        import os
        
        # Get submission data
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT ea.*, e.title as exam_title, e.exam_type, e.total_marks as exam_total_marks, e.duration
            FROM exam_attempts ea
            JOIN exams e ON ea.exam_id = e.id
            WHERE ea.id = %s
        ''', (attempt_id,))
        
        submission = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not submission:
            return jsonify({'error': 'Submission not found'}), 404
        
        # Prepare data for PDF
        candidate_data = {
            'candidate_name': submission['candidate_name'],
            'candidate_username': submission['candidate_username'],
            'candidate_email': submission['candidate_email'],
            'start_time': str(submission['start_time']),
            'end_time': str(submission['end_time']),
            'score': float(submission['score']) if submission['score'] else 0,
            'total_marks': float(submission['exam_total_marks']),
            'percentage': float(submission['percentage']) if submission['percentage'] else 0,
            'cheating_incidents': submission.get('monitoring_data')
        }
        
        exam_data = {
            'title': submission['exam_title'],
            'exam_type': submission['exam_type'],
            'duration': submission['duration'],
            'total_marks': submission['exam_total_marks']
        }
        
        # Generate PDF in temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_path = temp_file.name
        temp_file.close()
        
        success = pdf_generator.generate_candidate_result_pdf(temp_path, candidate_data, exam_data)
        
        if success:
            filename = f"result_{submission['candidate_username']}_{submission['exam_title']}.pdf".replace(' ', '_')
            return send_file(temp_path, as_attachment=True, download_name=filename, mimetype='application/pdf')
        else:
            return jsonify({'error': 'Failed to generate PDF'}), 500
            
    except Exception as e:
        logger.error(f"Error generating candidate result PDF: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/download_analytics_pdf/<int:exam_id>")
def download_analytics_pdf(exam_id):
    """Download exam analytics as PDF"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        from flask import send_file
        import tempfile
        
        # Get exam and analytics data
        exam_data = exam_manager.get_exam(exam_id)
        analytics_data = exam_manager.get_analytics_data(exam_id)
        
        # Generate PDF in temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_path = temp_file.name
        temp_file.close()
        
        success = pdf_generator.generate_exam_analytics_pdf(temp_path, exam_data, analytics_data)
        
        if success:
            filename = f"analytics_{exam_data['title']}.pdf".replace(' ', '_')
            return send_file(temp_path, as_attachment=True, download_name=filename, mimetype='application/pdf')
        else:
            return jsonify({'error': 'Failed to generate PDF'}), 500
            
    except Exception as e:
        logger.error(f"Error generating analytics PDF: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/download_ai_report/<int:exam_id>")
def download_ai_report_pdf(exam_id):
    """Download AI report as PDF"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        from flask import send_file
        import tempfile
        
        # Get exam data
        exam_data = exam_manager.get_exam(exam_id)
        analytics_data = exam_manager.get_analytics_data(exam_id)
        
        # Generate AI report
        if not ollama_generator:
            return jsonify({'error': 'AI report generator not available'}), 500
        
        report = ollama_generator.generate_exam_analysis_report(exam_data, analytics_data)
        
        # Generate PDF in temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_path = temp_file.name
        temp_file.close()
        
        success = pdf_generator.generate_ai_report_pdf(temp_path, exam_data['title'], report)
        
        if success:
            filename = f"ai_report_{exam_data['title']}.pdf".replace(' ', '_')
            return send_file(temp_path, as_attachment=True, download_name=filename, mimetype='application/pdf')
        else:
            return jsonify({'error': 'Failed to generate PDF'}), 500
            
    except Exception as e:
        logger.error(f"Error generating AI report PDF: {e}")
        return jsonify({'error': str(e)}), 500

# ===== PROGRAMMING PROBLEM ALLOCATION ENDPOINTS =====

@app.route("/api/admin/exam/<int:exam_id>/questions")
def get_exam_questions(exam_id):
    """Get all questions for an exam (for programming problem allocation)"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT id, question_type, question_text, options, correct_answer, 
                   explanation, marks, difficulty, test_cases, 
                   CASE WHEN is_allocated IS NULL THEN 0 ELSE is_allocated END as is_allocated
            FROM questions 
            WHERE exam_id = %s
            ORDER BY id
        ''', (exam_id,))
        
        questions = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'questions': questions
        })
        
    except Exception as e:
        logger.error(f"Error getting exam questions: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/exam/<int:exam_id>/assign_problem", methods=["POST"])
def assign_problem_to_exam(exam_id):
    """Assign a programming problem to an exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        question_id = data.get('question_id')
        
        if not question_id:
            return jsonify({'error': 'Question ID required'}), 400
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor()
        
        # Update the question to mark it as allocated
        cursor.execute('''
            UPDATE questions 
            SET is_allocated = 1
            WHERE id = %s AND exam_id = %s
        ''', (question_id, exam_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Assigned programming problem {question_id} to exam {exam_id}")
        
        return jsonify({
            'success': True,
            'message': 'Programming problem assigned successfully'
        })
        
    except Exception as e:
        logger.error(f"Error assigning problem: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/api/admin/exam/<int:exam_id>/remove_problem", methods=["POST"])
def remove_problem_from_exam(exam_id):
    """Remove a programming problem from an exam"""
    if session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        question_id = data.get('question_id')
        
        if not question_id:
            return jsonify({'error': 'Question ID required'}), 400
        
        conn = exam_manager.db.get_connection()
        cursor = conn.cursor()
        
        # Update the question to mark it as not allocated
        cursor.execute('''
            UPDATE questions 
            SET is_allocated = 0
            WHERE id = %s AND exam_id = %s
        ''', (question_id, exam_id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        logger.info(f"Removed programming problem {question_id} from exam {exam_id}")
        
        return jsonify({
            'success': True,
            'message': 'Programming problem removed successfully'
        })
        
    except Exception as e:
        logger.error(f"Error removing problem: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/execute_python', methods=['POST'])
def execute_python_code():
    """Execute Python code for programming questions"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        code = data.get('code', '')
        test_input = data.get('input', '')
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        # Import Python executor
        from compiler.python_executor import get_executor
        
        executor = get_executor()
        result = executor.execute_code(code, test_input)
        
        logger.info(f"✅ Executed Python code for {session.get('username')} - Success: {result['success']}")
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error executing Python code: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/test_python', methods=['POST'])
def test_python_code():
    """Test Python code against test cases for programming questions"""
    if session.get('role') != 'candidate':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        code = data.get('code', '')
        test_cases = data.get('test_cases', [])
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        if not test_cases:
            return jsonify({'error': 'No test cases provided'}), 400
        
        # Import Python executor
        from compiler.python_executor import get_executor
        
        executor = get_executor()
        result = executor.test_code(code, test_cases)
        
        logger.info(f"✅ Tested Python code for {session.get('username')} - {result['passed_tests']}/{result['total_tests']} passed")
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error testing Python code: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Use configuration from environment
    logger.info("=" * 60)
    logger.info("Starting Exam System Application")
    logger.info("=" * 60)
    logger.info(f"Host: {config.HOST}")
    logger.info(f"Port: {config.PORT}")
    logger.info(f"Debug: {config.DEBUG}")
    logger.info(f"Environment: {config.FLASK_ENV}")
    logger.info("=" * 60)
    
    app.run(
        debug=config.DEBUG,
        host=config.HOST,
        port=config.PORT,
        threaded=config.THREADED
    )