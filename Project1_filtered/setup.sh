#!/bin/bash
# CCTV RTSP Integration - Setup Script for Linux/Mac

echo ""
echo "========================================"
echo "CCTV RTSP Integration Setup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "[1/4] Python found:"
python3 --version
echo ""

# Create virtual environment
echo "[2/4] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists."
else
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "Virtual environment created successfully."
fi
echo ""

# Activate virtual environment
echo "[3/4] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi
echo "Virtual environment activated."
echo ""

# Install dependencies
echo "[4/4] Installing dependencies..."
echo "This may take 10-15 minutes on first run..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "Dependencies installed successfully."
echo ""

echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Open RTSP Camera app on your phone"
echo "2. Configure with: username=kiran, password=143800, port=1945"
echo "3. Note your phone's IP address"
echo "4. Run: streamlit run app.py"
echo "5. Add your camera in Camera Manager"
echo ""
