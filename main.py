"""
Test Framework - Main Runner
=============================
Generic test runner that imports test cases from tests/ folder,
executes them, and generates HTML reports.

Does NOT contain test logic - only framework setup and orchestration.
"""

import os
import sys
import re
import time
import importlib.util
from pathlib import Path
from datetime import datetime

from playwright.sync_api import sync_playwright, expect

import constants


class BrowserManager:
    """Manages browser lifecycle."""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
    
    def setup(self):
        """Initialize browser."""
        self.playwright = sync_playwright().start()
        headless = os.getenv("HEADLESS", "false").lower() == "true" or constants.BROWSER_HEADLESS
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.page = self.browser.new_page(
            viewport={
                "width": constants.BROWSER_VIEWPORT_WIDTH,
                "height": constants.BROWSER_VIEWPORT_HEIGHT,
            }
        )
        self.page.set_default_timeout(constants.BROWSER_TIMEOUT)
        return self.page
    
    def cleanup(self):
        """Close browser."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()


class TestResult:
    """Represents a single test result."""
    
    def __init__(self, name, status, message="", duration=0, error_details=""):
        self.name = name
        self.status = status  # "PASS", "FAIL", "SKIP"
        self.message = message
        self.duration = duration
        self.error_details = error_details
        self.timestamp = datetime.now().isoformat()


class TestRunner:
    """Orchestrates test execution."""
    
    def __init__(self):
        self.results = []
        self.browser_manager = BrowserManager()
    
    def check_dependencies(self):
        """Verify required packages and files exist."""
        print("\n" + "="*60)
        print("Checking Dependencies")
        print("="*60)
        
        # Check for uv
        uv_check = os.system("which uv > /dev/null 2>&1") == 0
        print(f"✓ uv" if uv_check else "✗ uv - MISSING")
        if not uv_check:
            print("ERROR: uv is required. Install from https://github.com/astral-sh/uv")
            return False
        
        # Check for playwright
        try:
            import playwright
            print("✓ playwright")
        except ImportError:
            print("✗ playwright - MISSING. Run: uv add playwright")
            return False
        
        # Check for jinja2 (for HTML reports)
        try:
            import jinja2
            print("✓ jinja2")
        except ImportError:
            print("✗ jinja2 - MISSING. Run: uv add jinja2")
            return False
        
        # Check for openpyxl (if test cases are Excel)
        test_cases_path = Path(constants.TEST_CASES_FILE)
        if test_cases_path.exists() and test_cases_path.suffix in [".xlsx", ".xls"]:
            try:
                import openpyxl
                print("✓ openpyxl (for Excel test cases)")
            except ImportError:
                print("✗ openpyxl - MISSING. Run: uv add openpyxl")
                return False
        else:
            print("ℹ openpyxl not required (no Excel test cases file)")
        
        print("✓ All dependencies OK\n")
        return True
    
    def load_test_modules(self):
        """Dynamically load all test modules from tests/ folder."""
        tests_dir = Path("tests")
        if not tests_dir.exists():
            print(f"✗ Tests folder not found at {tests_dir}")
            return []
        
        test_modules = []
        for test_file in sorted(tests_dir.glob("test_*.py")):
            try:
                spec = importlib.util.spec_from_file_location(test_file.stem, test_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                test_modules.append((test_file.stem, module))
            except Exception as e:
                print(f"✗ Failed to load {test_file.name}: {str(e)}")
        
        return test_modules
    
    def run_test(self, test_name, test_func):
        """Execute a single test and track result."""
        start_time = time.time()
        try:
            print(f"Running: {test_name}...", end=" ")
            test_func(self.browser_manager.page)
            duration = time.time() - start_time
            result = TestResult(test_name, "PASS", "", duration)
            print(f"✓ PASS ({duration:.2f}s)")
            return result
        except Exception as e:
            duration = time.time() - start_time
            error_msg = str(e)[:200]
            result = TestResult(test_name, "FAIL", error_msg, duration, str(e))
            print(f"✗ FAIL ({duration:.2f}s)")
            return result
    
    def run_all_tests(self):
        """Load and execute all tests."""
        # Check dependencies first
        if not self.check_dependencies():
            sys.exit(1)
        
        # Setup browser
        self.browser_manager.setup()
        
        try:
            # Load test modules
            test_modules = self.load_test_modules()
            if not test_modules:
                print("✗ No test modules found in tests/ folder")
                sys.exit(1)
            
            print(f"\n{'='*60}")
            print("Executing Tests")
            print(f"{'='*60}\n")
            
            # Run all test functions from all modules
            for module_name, module in test_modules:
                test_functions = [
                    (name, func) for name, func in vars(module).items()
                    if callable(func) and name.startswith("test_")
                ]
                
                for test_name, test_func in test_functions:
                    result = self.run_test(f"{module_name}::{test_name}", test_func)
                    self.results.append(result)
        
        finally:
            self.browser_manager.cleanup()
        
        # Print summary
        self.print_summary()
                
        # Return exit code
        failed = sum(1 for r in self.results if r.status == "FAIL")
        return 0 if failed == 0 else 1
    
    def print_summary(self):
        """Print test execution summary."""
        passed = sum(1 for r in self.results if r.status == "PASS")
        failed = sum(1 for r in self.results if r.status == "FAIL")
        total = len(self.results)
        total_duration = sum(r.duration for r in self.results)
        
        print(f"\n{'='*60}")
        print("Test Summary")
        print(f"{'='*60}")
        print(f"Total:    {total}")
        print(f"Passed:   {passed} ✓")
        print(f"Failed:   {failed} ✗")
        print(f"Duration: {total_duration:.2f}s")
        
        if failed > 0:
            print(f"\n{'Failed Tests:':}")
            for result in self.results:
                if result.status == "FAIL":
                    print(f"  ✗ {result.name}")
                    print(f"    {result.message}")
        
        print(f"{'='*60}\n")
    

def main():
    """Entry point."""
    runner = TestRunner()
    exit_code = runner.run_all_tests()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
