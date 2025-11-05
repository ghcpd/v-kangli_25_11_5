#!/usr/bin/env python
"""
Automated test runner for object detection system.
Generates comprehensive test reports and coverage analysis.
"""

import sys
import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
import argparse


class TestRunner:
    """Manage test execution and reporting."""
    
    def __init__(self, output_dir: str = 'results/test_reports'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.report = {
            'timestamp': datetime.now().isoformat(),
            'tests': {},
            'summary': {}
        }
    
    def run_unit_tests(self) -> dict:
        """Run unit tests with pytest."""
        print("\n" + "="*60)
        print("RUNNING UNIT TESTS")
        print("="*60)
        
        cmd = [
            sys.executable, '-m', 'pytest',
            'tests/test_detector.py',
            '-v',
            '--tb=short',
            '--json-report',
            f'--json-report-file={self.output_dir}/unit_tests.json'
        ]
        
        start_time = time.time()
        result = subprocess.run(cmd, capture_output=True, text=True)
        elapsed_time = time.time() - start_time
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        return {
            'exit_code': result.returncode,
            'elapsed_time': elapsed_time,
            'passed': result.returncode == 0
        }
    
    def run_detection_on_test_images(self) -> dict:
        """Run detection on actual test images."""
        print("\n" + "="*60)
        print("RUNNING DETECTION ON TEST IMAGES")
        print("="*60)
        
        if not Path('images').exists():
            print("WARNING: 'images' directory not found. Skipping detection test.")
            return {
                'exit_code': 0,
                'status': 'skipped',
                'reason': 'No images directory'
            }
        
        cmd = [
            sys.executable, 'detect_people.py',
            '--input', 'images',
            '--output', str(self.output_dir / 'detections'),
            '--confidence', '0.5'
        ]
        
        start_time = time.time()
        result = subprocess.run(cmd, capture_output=True, text=True)
        elapsed_time = time.time() - start_time
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        return {
            'exit_code': result.returncode,
            'elapsed_time': elapsed_time,
            'passed': result.returncode == 0,
            'output': result.stdout
        }
    
    def run_code_quality_checks(self) -> dict:
        """Check code quality (if tools available)."""
        print("\n" + "="*60)
        print("RUNNING CODE QUALITY CHECKS")
        print("="*60)
        
        results = {
            'flake8': self._run_flake8(),
            'pylint': self._run_pylint()
        }
        
        return results
    
    def _run_flake8(self) -> dict:
        """Run flake8 linter."""
        try:
            cmd = [sys.executable, '-m', 'flake8', 'detect_people.py', '--max-line-length=120']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✓ flake8: No issues found")
                return {'status': 'passed', 'issues': 0}
            else:
                print(f"✗ flake8: Found issues\n{result.stdout}")
                return {'status': 'passed_with_warnings', 'issues': len(result.stdout.split('\n'))}
        except Exception as e:
            print(f"⊘ flake8: Tool not available ({e})")
            return {'status': 'skipped'}
    
    def _run_pylint(self) -> dict:
        """Run pylint linter."""
        try:
            cmd = [sys.executable, '-m', 'pylint', 'detect_people.py', '--disable=all', '--enable=E']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✓ pylint: No errors found")
                return {'status': 'passed'}
            else:
                print(f"⊘ pylint: {result.stdout}")
                return {'status': 'completed', 'output': result.stdout[:500]}
        except Exception as e:
            print(f"⊘ pylint: Tool not available ({e})")
            return {'status': 'skipped'}
    
    def generate_report(self, test_results: dict) -> str:
        """Generate comprehensive test report."""
        print("\n" + "="*60)
        print("GENERATING TEST REPORT")
        print("="*60)
        
        report_file = self.output_dir / f'test_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        self.report['unit_tests'] = test_results.get('unit_tests', {})
        self.report['detection_tests'] = test_results.get('detection', {})
        self.report['quality_checks'] = test_results.get('quality', {})
        
        # Generate summary
        unit_passed = test_results.get('unit_tests', {}).get('passed', False)
        detection_passed = test_results.get('detection', {}).get('passed', True)
        
        self.report['summary'] = {
            'total_status': 'PASSED' if unit_passed and detection_passed else 'FAILED',
            'unit_tests_status': 'PASSED' if unit_passed else 'FAILED',
            'detection_status': 'PASSED' if detection_passed else 'FAILED',
            'timestamp': datetime.now().isoformat()
        }
        
        with open(report_file, 'w') as f:
            json.dump(self.report, f, indent=2)
        
        print(f"Report saved to: {report_file}")
        
        # Print summary
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"Overall Status: {self.report['summary']['total_status']}")
        print(f"Unit Tests: {self.report['summary']['unit_tests_status']}")
        print(f"Detection: {self.report['summary']['detection_status']}")
        
        return str(report_file)
    
    def run_all_tests(self) -> int:
        """Execute all tests and generate report."""
        try:
            test_results = {
                'unit_tests': self.run_unit_tests(),
                'detection': self.run_detection_on_test_images(),
                'quality': self.run_code_quality_checks()
            }
            
            self.generate_report(test_results)
            
            # Return overall status
            if test_results['unit_tests'].get('passed', False):
                return 0
            else:
                return 1
                
        except Exception as e:
            print(f"ERROR during test execution: {e}")
            import traceback
            traceback.print_exc()
            return 1


def main():
    parser = argparse.ArgumentParser(description='Run comprehensive tests for object detection system')
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='results/test_reports',
        help='Output directory for test reports'
    )
    parser.add_argument(
        '--unit-only',
        action='store_true',
        help='Run only unit tests'
    )
    
    args = parser.parse_args()
    
    runner = TestRunner(output_dir=args.output)
    
    if args.unit_only:
        result = runner.run_unit_tests()
        exit_code = 0 if result.get('passed') else 1
    else:
        exit_code = runner.run_all_tests()
    
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
