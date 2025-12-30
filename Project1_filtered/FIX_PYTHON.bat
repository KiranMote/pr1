@echo off
REM Fix Python Installation

echo.
echo ========================================
echo PYTHON INSTALLATION CORRUPTED
echo ========================================
echo.
echo The Python installation at:
echo C:\Program Files\Python313\python.exe
echo is corrupted (missing encodings module)
echo.
echo SOLUTION:
echo ===========
echo.
echo Option 1: Uninstall and Reinstall Python
echo -------------------------------------------
echo 1. Go to: Control Panel → Programs → Programs and Features
echo 2. Find "Python 3.13" and click Uninstall
echo 3. During uninstall, select "Remove Python 3.13 for all users"
echo 4. Download fresh Python from: https://www.python.org/downloads/
echo 5. Run installer and check "Add Python to PATH"
echo 6. Run setup.bat again
echo.
echo Option 2: Use Windows Package Manager (Recommended)
echo -------------------------------------------
echo.
echo 1. Run this command in PowerShell (as Administrator):
echo.
echo    winget uninstall Python.Python.3.13
echo    winget install Python.Python.3.11 --accept-source-agreements --accept-package-agreements
echo.
echo 2. Then run: setup.bat
echo.
echo Option 3: Download Python Standalone
echo -------------------------------------------
echo 1. Go to: https://www.python.org/downloads/
echo 2. Download "Windows embeddable package" for Python 3.11
echo 3. Extract to: C:\Python311
echo 4. Run: setup.bat
echo.
echo ========================================
echo.
pause
