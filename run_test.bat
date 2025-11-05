@echo off
REM One-click test runner for Windows

echo.
echo =========================================================================
echo     OBJECT DETECTION SYSTEM - AUTOMATED TEST RUNNER
echo =========================================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not available. Please run setup.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM Create results directory
if not exist "results\test_reports" (
    mkdir results\test_reports
)

REM Run the test runner
echo Running tests...
python run_test.py

pause
