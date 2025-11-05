@echo off
echo ============================================
echo Elliptic Curve Order Calculator
echo Starting Flask Server...
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if SageMath is installed
sage --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: SageMath is not found in PATH
    echo Please install SageMath from https://www.sagemath.org/
    echo Or make sure it's added to your system PATH
    echo.
    echo You can continue, but calculations will fail without SageMath
    echo.
    pause
)

REM Check if dependencies are installed
pip show flask >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
)

echo Starting server at http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py

pause
