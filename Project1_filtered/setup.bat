@echo off
REM CCTV RTSP Integration - Setup Script for Windows

echo.
echo ========================================
echo CCTV RTSP Integration Setup
echo ========================================
echo.

REM Check if Python is installed
set PYTHON_PATH=C:\Program Files\Python312\python.exe
if not exist "%PYTHON_PATH%" (
    echo ERROR: Python not found at %PYTHON_PATH%
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python found: 
"%PYTHON_PATH%" --version
echo.

REM Create virtual environment
echo [2/4] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists.
) else (
    "%PYTHON_PATH%" -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully.
)
echo.

REM Activate virtual environment
echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo Virtual environment activated.
echo.

REM Install dependencies
echo [4/4] Installing dependencies...
echo This may take 10-15 minutes on first run...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully.
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Open RTSP Camera app on your phone
echo 2. Configure with: username=kiran, password=143800, port=1945
echo 3. Note your phone's IP address
echo 4. Run: streamlit run app.py
echo 5. Add your camera in Camera Manager
echo.
pause
