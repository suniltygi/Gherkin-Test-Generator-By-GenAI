#!/usr/bin/env python3
"""Verify that the setup is correct and all dependencies are available."""

import sys

def check_imports():
    """Check if all required modules can be imported."""
    print("Checking imports...")
    
    try:
        import playwright
        print("✓ playwright")
    except ImportError:
        print("✗ playwright - Run: pip install playwright")
        return False
    
    try:
        import openai
        print("✓ openai")
    except ImportError:
        print("✗ openai - Run: pip install openai")
        return False
    
    try:
        import bs4
        print("✓ beautifulsoup4")
    except ImportError:
        print("✗ beautifulsoup4 - Run: pip install beautifulsoup4")
        return False
    
    try:
        import dotenv
        print("✓ python-dotenv")
    except ImportError:
        print("✗ python-dotenv - Run: pip install python-dotenv")
        return False
    
    try:
        from src.browser_scanner import BrowserScanner
        print("✓ src.browser_scanner")
    except ImportError as e:
        print(f"✗ src.browser_scanner - {e}")
        return False
    
    try:
        from src.element_detector import ElementDetector
        print("✓ src.element_detector")
    except ImportError as e:
        print(f"✗ src.element_detector - {e}")
        return False
    
    try:
        from src.gherkin_generator import GherkinGenerator
        print("✓ src.gherkin_generator")
    except ImportError as e:
        print(f"✗ src.gherkin_generator - {e}")
        return False
    
    try:
        from src.utils import ensure_output_dir
        print("✓ src.utils")
    except ImportError as e:
        print(f"✗ src.utils - {e}")
        return False
    
    return True

def check_env():
    """Check if environment variables are set."""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    print("\nChecking environment...")
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"✓ OPENAI_API_KEY is set ({api_key[:10]}...)")
    else:
        print("✗ OPENAI_API_KEY not set - Create .env file with your API key")
        return False
    
    return True

def check_playwright_browsers():
    """Check if Playwright browsers are installed."""
    print("\nChecking Playwright browsers...")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("✓ Chromium browser is installed")
                return True
            except Exception as e:
                print(f"✗ Chromium browser not found - Run: playwright install chromium")
                print(f"  Error: {e}")
                return False
    except Exception as e:
        print(f"✗ Could not check Playwright browsers: {e}")
        return False

def main():
    """Run all checks."""
    print("=" * 60)
    print("BDD Test Generator - Setup Verification")
    print("=" * 60)
    
    all_ok = True
    
    if not check_imports():
        all_ok = False
    
    if not check_env():
        all_ok = False
        print("\nNote: You can still test the code structure without an API key")
        print("      but Gherkin generation will use fallback scenarios.")
    
    if not check_playwright_browsers():
        all_ok = False
    
    print("\n" + "=" * 60)
    if all_ok:
        print("✓ All checks passed! You're ready to use the tool.")
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

