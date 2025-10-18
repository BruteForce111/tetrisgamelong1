#!/usr/bin/env python3
"""
Simple launcher for the Subscription Tracker web application.
"""

import subprocess
import sys
import webbrowser
import time
import threading

def open_browser():
    """Open browser after a short delay."""
    time.sleep(2)
    webbrowser.open('http://localhost:5000')

def main():
    """Main function to run the subscription tracker."""
    print("🚀 Starting Subscription Tracker...")
    print("📱 Web interface will open at: http://localhost:5000")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Run the Flask application
        subprocess.run([sys.executable, 'web_subscription_tracker.py'])
    except KeyboardInterrupt:
        print("\n👋 Subscription Tracker stopped. Goodbye!")

if __name__ == "__main__":
    main()