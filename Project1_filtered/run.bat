@echo off
REM CCTV RTSP Integration - Run Script

echo.
echo ========================================
echo CCTV RTSP Integration & AI Attendance
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo Virtual environment not found. Running setup...
    call setup.bat
    if errorlevel 1 (
        echo Setup failed!
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo.
echo Starting Streamlit application...
echo The app will open at http://localhost:8501
echo Press Ctrl+C to stop the server
echo.

streamlit run app.py

pause
