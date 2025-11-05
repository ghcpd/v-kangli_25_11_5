@echo off
REM Object Detection System Setup Script for Windows

echo.
echo ===================================================
echo   Object Detection System - Windows Setup
echo ===================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Python version check...
python --version

REM Create virtual environment
echo.
echo [2/5] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Upgrade pip
echo.
echo [4/5] Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo WARNING: pip upgrade had issues, continuing anyway...
)

REM Install requirements
echo.
echo [5/5] Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Create output directories
echo.
echo Creating output directories...
if not exist "results" mkdir results
if not exist "results\detections" mkdir results\detections
if not exist "results\reports" mkdir results\reports
if not exist "results\test_reports" mkdir results\test_reports

echo.
echo ===================================================
echo   Setup completed successfully!
echo ===================================================
echo.
echo To run detection:
echo   python detect_people.py --input images --output results\detections
echo.
echo To run tests:
echo   python run_tests.py --output results\test_reports
echo.
echo To run unit tests only:
echo   pytest tests\ -v
echo.
echo ===================================================
echo.
pause
