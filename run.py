#!/usr/bin/env python3
"""
Simple runner script for the BDD test generator.
Usage: python run.py <url>
"""

import sys
import asyncio
from src.main import process_url

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run.py <url>")
        print("Example: python run.py https://example.com")
        sys.exit(1)
    
    url = sys.argv[1]
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    
    try:
        filepath = asyncio.run(process_url(url))
        print(f"\n✓ Complete! Feature file saved to: {filepath}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

