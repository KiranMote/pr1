#!/bin/bash
# CCTV RTSP Integration - Run Script

echo ""
echo "========================================"
echo "CCTV RTSP Integration & AI Attendance"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    bash setup.sh
    if [ $? -ne 0 ]; then
        echo "Setup failed!"
        exit 1
    fi
fi

# Activate virtual environment
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi

echo ""
echo "Starting Streamlit application..."
echo "The app will open at http://localhost:8501"
echo "Press Ctrl+C to stop the server"
echo ""

streamlit run app.py
