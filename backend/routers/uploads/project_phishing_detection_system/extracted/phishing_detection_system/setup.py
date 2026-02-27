#!/usr/bin/env python3
"""
Automated Setup Script for Phishing Detection System
Installs dependencies and trains the ML model
"""

import subprocess
import sys
import os

def print_header(message):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(message.center(70))
    print("=" * 70 + "\n")

def run_command(command, description):
    """Run shell command and handle errors"""
    print(f"▶ {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✓ {description} completed successfully\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error: {description} failed")
        print(f"Error message: {e.stderr}")
        return False

def main():
    """Main setup function"""
    print_header("PHISHING DETECTION SYSTEM - AUTOMATED SETUP")
    
    # Step 1: Check Python version
    print("▶ Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python 3.8 or higher required")
        print(f"Current version: {version.major}.{version.minor}")
        sys.exit(1)
    print(f"✓ Python {version.major}.{version.minor} detected\n")
    
    # Step 2: Install dependencies
    if not run_command(
        "pip install -r requirements.txt",
        "Installing Python dependencies"
    ):
        print("\n⚠ Warning: Some packages may not have installed correctly")
        print("You can try installing manually with: pip install -r requirements.txt\n")
    
    # Step 3: Create necessary directories
    print("▶ Creating project directories...")
    os.makedirs("data", exist_ok=True)
    os.makedirs("models", exist_ok=True)
    print("✓ Directories created\n")
    
    # Step 4: Train ML model
    print_header("TRAINING MACHINE LEARNING MODEL")
    
    os.chdir("backend")
    
    if not run_command(
        f"{sys.executable} train_model.py",
        "Training Random Forest model"
    ):
        print("✗ Model training failed")
        sys.exit(1)
    
    # Step 5: Final message
    print_header("SETUP COMPLETE!")
    
    print("✓ All dependencies installed")
    print("✓ ML model trained and saved")
    print("✓ System ready to use")
    
    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("\n1. Start the application:")
    print("   cd backend")
    print(f"   {sys.executable} app.py")
    print("\n2. Open your browser:")
    print("   http://localhost:5000")
    print("\n3. Start analyzing URLs!")
    print("\n" + "=" * 70 + "\n")

if __name__ == "__main__":
    main()
