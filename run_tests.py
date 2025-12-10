#!/usr/bin/env python3
"""
Test runner script for the Azhar E-Commerce Demo App
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path


def run_command(command, description):
    """Run a command and return the result"""
    print(f"\n{'='*60}")
    print(f"🔄 {description}")
    print(f"{'='*60}")
    print(f"Command: {' '.join(command)}")
    print()
    
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        print(f"Return code: {e.returncode}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False


def install_dependencies():
    """Install test dependencies"""
    print("📦 Installing test dependencies...")
    return run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      "Installing dependencies from requirements.txt")


def run_tests(test_type="all", verbose=False, coverage=False):
    """Run the test suite"""
    
    # Base pytest command
    cmd = [sys.executable, "-m", "pytest"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend(["--cov=backend", "--cov-report=html", "--cov-report=term-missing"])
    
    # Add test selection based on type
    if test_type == "unit":
        cmd.extend(["-m", "unit", "tests/test_database.py"])
        description = "Running unit tests"
    elif test_type == "api":
        cmd.extend(["-m", "not slow", "tests/test_api.py"])
        description = "Running API tests"
    elif test_type == "integration":
        cmd.extend(["-m", "integration", "tests/test_api.py"])
        description = "Running integration tests"
    elif test_type == "performance":
        cmd.extend(["-m", "performance", "tests/test_edge_cases.py::TestPerformance"])
        description = "Running performance tests"
    elif test_type == "edge_cases":
        cmd.extend(["-m", "edge_cases", "tests/test_edge_cases.py::TestEdgeCases", "tests/test_edge_cases.py::TestSecurityBasics"])
        description = "Running edge case tests"
    elif test_type == "fast":
        cmd.extend(["-m", "not slow", "tests/"])
        description = "Running fast tests only"
    else:  # all tests
        cmd.append("tests/")
        description = "Running all tests"
    
    return run_command(cmd, description)


def check_code_style():
    """Check code style with flake8 if available"""
    try:
        result = subprocess.run([sys.executable, "-m", "flake8", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            return run_command([sys.executable, "-m", "flake8", "backend/", "tests/"], 
                             "Checking code style with flake8")
        else:
            print("⚠️  flake8 not installed, skipping style check")
            return True
    except FileNotFoundError:
        print("⚠️  flake8 not available, skipping style check")
        return True


def run_app_locally():
    """Start the Flask app locally for manual testing"""
    print("\n🚀 Starting Flask application for manual testing...")
    print("The app will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    
    env = os.environ.copy()
    env['FLASK_ENV'] = 'development'
    env['USE_MEMORY_DB'] = 'true'
    
    try:
        subprocess.run([sys.executable, "backend/app.py"], env=env)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Test runner for Azhar E-Commerce Demo App')
    parser.add_argument('action', choices=['test', 'install', 'style', 'run', 'all'], 
                       help='Action to perform')
    parser.add_argument('--type', choices=['all', 'unit', 'api', 'integration', 'performance', 'edge_cases', 'fast'],
                       default='all', help='Type of tests to run')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    parser.add_argument('--coverage', action='store_true', help='Generate coverage report')
    
    args = parser.parse_args()
    
    # Change to the project root directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    print("🧪 Azhar E-Commerce Demo App Test Runner")
    print(f"📁 Working directory: {os.getcwd()}")
    
    success = True
    
    if args.action == 'install':
        success = install_dependencies()
    
    elif args.action == 'test':
        success = run_tests(args.type, args.verbose, args.coverage)
    
    elif args.action == 'style':
        success = check_code_style()
    
    elif args.action == 'run':
        run_app_locally()
        return  # No success/failure for interactive mode
    
    elif args.action == 'all':
        print("🔄 Running complete test suite...")
        
        # Install dependencies
        if not install_dependencies():
            success = False
        
        # Check code style
        if success and not check_code_style():
            success = False
        
        # Run fast tests first
        if success and not run_tests('fast', args.verbose, False):
            success = False
        
        # Run all tests with coverage
        if success and not run_tests('all', args.verbose, args.coverage):
            success = False
    
    # Print final result
    print(f"\n{'='*60}")
    if success:
        print("✅ All operations completed successfully!")
        if args.coverage and args.action in ['test', 'all']:
            print("📊 Coverage report generated in htmlcov/index.html")
    else:
        print("❌ Some operations failed!")
        sys.exit(1)
    print(f"{'='*60}")


if __name__ == "__main__":
    main()