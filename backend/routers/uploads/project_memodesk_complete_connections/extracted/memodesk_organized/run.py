#!/usr/bin/env python3
"""
MemoDesk Startup Script
Ensures the app runs from the correct directory
"""
import os
import sys

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Change to the script directory (project root)
os.chdir(script_dir)

print(f"📂 Working directory: {os.getcwd()}")
print(f"✓ Templates folder: {os.path.exists('templates')}")
print(f"✓ Static folder: {os.path.exists('static')}")
print()

# Verify folder structure
if not os.path.exists('templates'):
    print("❌ ERROR: 'templates' folder not found!")
    print("   Make sure you're running this from the project root directory")
    sys.exit(1)

if not os.path.exists('static'):
    print("❌ ERROR: 'static' folder not found!")
    sys.exit(1)

# Import and run the Flask app
from app import app, init_db

if __name__ == '__main__':
    init_db()
    print("✅ Database initialized")
    print("🚀 Starting server at http://localhost:5000")
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)
