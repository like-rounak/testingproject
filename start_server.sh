#!/bin/bash

echo "============================================"
echo "Elliptic Curve Order Calculator"
echo "Starting Flask Server..."
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.7+ from https://www.python.org/"
    exit 1
fi

# Check if SageMath is installed
if ! command -v sage &> /dev/null; then
    echo "WARNING: SageMath is not found in PATH"
    echo "Please install SageMath from https://www.sagemath.org/"
    echo "Or make sure it's added to your system PATH"
    echo ""
    echo "You can continue, but calculations will fail without SageMath"
    echo ""
    read -p "Press Enter to continue..."
fi

# Check if dependencies are installed
if ! python3 -c "import flask" &> /dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

echo "Starting server at http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""
python3 app.py
