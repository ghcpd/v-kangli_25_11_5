# Object Detection System - Windows Setup Script (PowerShell)

# Colors for output
$SuccessColor = "Green"
$ErrorColor = "Red"
$InfoColor = "Cyan"

function Write-Header {
    param([string]$Message)
    Write-Host "`n" + "="*60
    Write-Host $Message -ForegroundColor $InfoColor
    Write-Host "="*60 + "`n"
}

function Write-Success {
    param([string]$Message)
    Write-Host "✓ $Message" -ForegroundColor $SuccessColor
}

function Write-Error {
    param([string]$Message)
    Write-Host "✗ $Message" -ForegroundColor $ErrorColor
}

Write-Header "Object Detection System - Windows Setup"

# Check if Python is installed
Write-Host "Checking Python installation..."
try {
    $pythonVersion = python --version 2>&1
    Write-Success "Python found: $pythonVersion"
} catch {
    Write-Error "Python is not installed or not in PATH"
    Write-Host "Please install Python 3.8+ from https://www.python.org/" -ForegroundColor Yellow
    exit 1
}

# Create virtual environment
Write-Host "`nChecking virtual environment..."
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to create virtual environment"
        exit 1
    }
    Write-Success "Virtual environment created"
} else {
    Write-Success "Virtual environment already exists"
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
& ".\venv\Scripts\Activate.ps1"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to activate virtual environment"
    exit 1
}
Write-Success "Virtual environment activated"

# Upgrade pip
Write-Host "Upgrading pip..."
python -m pip install --upgrade pip --quiet
Write-Success "pip upgraded"

# Install requirements
Write-Host "Installing dependencies from requirements.txt..."
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to install dependencies"
    exit 1
}
Write-Success "Dependencies installed"

# Create output directories
Write-Host "Creating output directories..."
@("results", "results\detections", "results\reports", "results\test_reports") | ForEach-Object {
    if (-not (Test-Path $_)) {
        New-Item -ItemType Directory -Path $_ -Force | Out-Null
    }
}
Write-Success "Output directories created"

Write-Header "Setup completed successfully!"

Write-Host "Next steps:`n" -ForegroundColor $InfoColor
Write-Host "1. To run detection on images:"
Write-Host "   python detect_people.py --input images --output results\detections`n"
Write-Host "2. To run comprehensive tests:"
Write-Host "   python run_tests.py --output results\test_reports`n"
Write-Host "3. To run unit tests only:"
Write-Host "   pytest tests\ -v`n"
Write-Host "4. To check test results:"
Write-Host "   Get-Content results\test_reports\*.json | ConvertFrom-Json | Format-List`n"
