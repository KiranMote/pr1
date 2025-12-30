@echo off
REM Test Python installation

echo Testing Python installation...
"C:\Program Files\Python313\python.exe" --version
"C:\Program Files\Python313\python.exe" -c "import sys; print(sys.prefix)"
"C:\Program Files\Python313\python.exe" -c "import encodings; print('Encodings OK')"

pause
