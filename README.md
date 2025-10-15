# Python Compiler - Practice Problems

A web-based Python compiler with 10 basic programming problems to help you practice Python programming skills.

## Features

- **10 Basic Python Problems**: From simple "Hello World" to more complex algorithms
- **3 Test Cases per Problem**: Each problem comes with comprehensive test cases
- **Real-time Code Execution**: Run your code and see immediate results
- **Automated Testing**: Test your solutions against predefined test cases
- **Progress Tracking**: Keep track of completed problems
- **Modern UI**: Beautiful, responsive interface with syntax highlighting
- **Safe Execution**: Code runs in a sandboxed environment with timeout protection
- **15-Minute Exam Timer**: Overall test duration with per-question timing

## Problems Included

1. **Hello World** - Basic function that returns a string
2. **Add Two Numbers** - Function to add two numbers
3. **Find Maximum** - Find the maximum value in a list
4. **Check Even or Odd** - Determine if a number is even or odd
5. **Count Vowels** - Count vowels in a string
6. **Reverse String** - Reverse a given string
7. **Factorial** - Calculate factorial of a number
8. **Check Prime** - Check if a number is prime
9. **Sum of List** - Calculate sum of numbers in a list
10. **Find Length** - Find string length without using len()

## Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements_flask.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Open in Browser**:
   Navigate to `http://localhost:5000`

## How to Use

1. **Select a Problem**: Click on any problem from the sidebar
2. **Write Your Code**: Use the code editor to write your solution
3. **Test Your Solution**: Click "Test Solution" to run against test cases
4. **Run Code**: Click "Run Code" to execute your code without testing
5. **Track Progress**: View your progress with the progress button

## Keyboard Shortcuts

- `Ctrl/Cmd + Enter`: Run code
- `Ctrl/Cmd + Shift + Enter`: Test solution

## File Structure

```
├── app.py                 # Flask backend application
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── style.css         # CSS styles
│   └── script.js         # JavaScript functionality
├── requirements_flask.txt # Python dependencies
└── README.md             # This file
```

## API Endpoints

- `GET /` - Main application page
- `GET /api/problems` - Get all problems
- `GET /api/problems/<id>` - Get specific problem
- `POST /api/execute` - Execute code with testing
- `POST /api/run` - Execute code without testing

## Security Features

- **Code Timeout**: All code execution is limited to 5 seconds
- **Sandboxed Execution**: Code runs in temporary files
- **Input Validation**: All inputs are validated before processing
- **Error Handling**: Comprehensive error handling and user feedback

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Code Execution**: Python subprocess with timeout
- **Styling**: Modern CSS with gradients and animations
- **Icons**: Font Awesome

## Contributing

Feel free to add more problems or improve the existing ones! Each problem should include:
- Clear description
- Function signature
- 3 test cases with different scenarios
- Starter code template

## License

This project is open source and available under the MIT License.
