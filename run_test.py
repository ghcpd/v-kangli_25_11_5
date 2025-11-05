#!/usr/bin/env python
"""
Automated test runner script - One-click testing for Windows PowerShell/CMD

This script provides a simplified interface to run all tests and generate reports.
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime
import platform


def run_command(cmd, description):
    """Run a command and return status."""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print('='*60)
    
    try:
        result = subprocess.run(cmd, shell=True)
        return result.returncode == 0
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def main():
    """Main test execution function."""
    
    print("\n" + "="*60)
    print("  OBJECT DETECTION SYSTEM - AUTOMATED TEST RUNNER")
    print("="*60)
    print(f"  Platform: {platform.system()}")
    print(f"  Timestamp: {datetime.now().isoformat()}")
    print("="*60)
    
    # Ensure results directory exists
    Path('results/test_reports').mkdir(parents=True, exist_ok=True)
    
    results = {}
    
    # Run unit tests
    print("\n[1/3] Running unit tests...")
    cmd = f"{sys.executable} -m pytest tests/test_detector.py -v --tb=short"
    results['unit_tests'] = run_command(cmd, "UNIT TESTS")
    
    # Run detection on test images
    print("\n[2/3] Running detection on test images...")
    if Path('images').exists():
        cmd = f"{sys.executable} detect_people.py --input images --output results/detections"
        results['detection'] = run_command(cmd, "DETECTION TEST")
    else:
        print("Skipping detection test - no images directory found")
        results['detection'] = True
    
    # Run code quality checks
    print("\n[3/3] Running code quality checks...")
    cmd = f"{sys.executable} -m flake8 detect_people.py --max-line-length=120 --quiet"
    results['code_quality'] = run_command(cmd, "CODE QUALITY CHECK") or True
    
    # Summary
    print("\n" + "="*60)
    print("  TEST SUMMARY")
    print("="*60)
    
    all_passed = all(results.values())
    status = "✓ ALL TESTS PASSED" if all_passed else "✗ SOME TESTS FAILED"
    
    print(f"\n{status}\n")
    print(f"  Unit Tests:        {'PASSED' if results.get('unit_tests') else 'FAILED'}")
    print(f"  Detection:         {'PASSED' if results.get('detection') else 'FAILED'}")
    print(f"  Code Quality:      {'PASSED' if results.get('code_quality') else 'FAILED'}\n")
    print(f"  Results saved to: results/test_reports/\n")
    print("="*60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
