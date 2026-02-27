#!/bin/bash
# MemoDesk Startup Script for Mac/Linux

echo ""
echo "===================================="
echo "  MemoDesk - Starting Application"
echo "===================================="
echo ""

# Change to the directory where this script is located
cd "$(dirname "$0")"

echo "Current directory: $(pwd)"
echo ""

# Check if templates folder exists
if [ ! -d "templates" ]; then
    echo "❌ ERROR: templates folder not found!"
    echo "   Make sure you're running this from the project root"
    exit 1
fi

# Check if static folder exists
if [ ! -d "static" ]; then
    echo "❌ ERROR: static folder not found!"
    exit 1
fi

echo "✓ Folders verified successfully"
echo ""
echo "Starting Flask server..."
echo ""

python3 run.py
