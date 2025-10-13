#!/usr/bin/env python3
"""
Startup script for the Python Compiler application
"""

import os
import sys
import webbrowser
import time
import threading
from app import app

def open_browser():
    """Open browser after a short delay"""
    time.sleep(1.5)
    webbrowser.open('http://localhost:5000')

def main():
    print("=" * 60)
    print("🐍 Python Compiler - Practice Problems")
    print("=" * 60)
    print("Starting Flask application...")
    print("📚 10 Basic Python Problems with Test Cases")
    print("🌐 Web Interface: http://localhost:5000")
    print("=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Run the Flask app
        app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("👋 Server stopped. Thank you for using Python Compiler!")
        print("=" * 60)

if __name__ == "__main__":
    main()
