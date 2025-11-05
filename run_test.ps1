# One-click test runner for Windows PowerShell

$ErrorActionPreference = "Continue"

function Write-Header {
    Write-Host "`n" + "="*70
    Write-Host $args[0] -ForegroundColor Cyan
    Write-Host "="*70 + "`n"
}

Write-Header "OBJECT DETECTION SYSTEM - AUTOMATED TEST RUNNER"

# Check Python
Write-Host "Checking Python installation..."
python --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found. Please run setup.ps1 first." -ForegroundColor Red
    exit 1
}

# Activate venv if exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..."
    & ".\venv\Scripts\Activate.ps1"
}

# Ensure results directory
$testReportsDir = "results/test_reports"
if (-not (Test-Path $testReportsDir)) {
    New-Item -ItemType Directory -Path $testReportsDir -Force | Out-Null
}

# Run tests
Write-Host "Running tests...`n"
python run_test.py

Write-Host "`n" + "="*70
Write-Host "Test run completed. Check results/test_reports/ for detailed reports."
Write-Host "="*70 + "`n"
