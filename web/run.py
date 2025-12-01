#!/usr/bin/env python3
"""
HOMSA Web Application Startup Script
"""

import os
import sys
import webbrowser
from threading import Timer

def open_browser():
    """Open the default web browser to the HOMSA app."""
    webbrowser.open('http://127.0.0.1:5000')

def main():
    # Add the project root to the Python path
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, project_root)
    
    try:
        from web.app import app
        
        print("🎤 Starting HOMSA Web Interface...")
        print("📱 App will be available at: http://127.0.0.1:5000")
        print("🔄 Processing engine ready!")
        print("⚡ Press Ctrl+C to stop the server")
        print("-" * 50)
        
        # Open browser after a short delay
        Timer(1.5, open_browser).start()
        
        # Start the Flask application
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=True,
            use_reloader=False  # Disable reloader to prevent browser opening twice
        )
        
    except ImportError as e:
        print(f"❌ Error importing HOMSA app: {e}")
        print("💡 Make sure you're running from the project root directory")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()