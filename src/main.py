"""Main entry point for the BDD test generator."""

import asyncio
import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

try:
    from .browser_scanner import BrowserScanner
    from .element_detector import ElementDetector
    from .gherkin_generator import GherkinGenerator
    from .utils import ensure_output_dir, sanitize_filename
except ImportError:
    from browser_scanner import BrowserScanner
    from element_detector import ElementDetector
    from gherkin_generator import GherkinGenerator
    from utils import ensure_output_dir, sanitize_filename


async def process_url(url: str, headless: bool = True) -> str:
    """
    Main workflow: scan URL, detect elements, generate Gherkin scenarios.
    
    Args:
        url: The URL to process
        headless: Whether to run browser in headless mode
        
    Returns:
        Path to the generated .feature file
    """
    print(f"\n{'='*60}")
    print(f"Processing URL: {url}")
    print(f"{'='*60}\n")
    
    detections: Dict[str, Any] = {
        "url": url,
        "title": "",
        "hover_elements": [],
        "hover_results": [],
        "popup_info": []
    }
    
    # Step 1: Scan the page
    print("Step 1: Scanning page...")
    async with BrowserScanner(headless=headless) as scanner:
        page_info = await scanner.scan_page(url)
        detections["title"] = page_info.get("title", "Page")
        html = page_info.get("initial_elements", {}).get("html", "")
        
        # Step 2: Detect hoverable elements
        print("Step 2: Detecting hoverable elements...")
        hover_elements = await scanner.detect_hoverable_elements()
        detections["hover_elements"] = hover_elements
        print(f"Found {len(hover_elements)} hoverable elements")
        
        # Step 3: Test hover interactions
        print("Step 3: Testing hover interactions...")
        hover_results = []
        for i, elem in enumerate(hover_elements[:5], 1):  # Test top 5
            print(f"  Testing hover {i}/{min(5, len(hover_elements))}...")
            result = await scanner.simulate_hover(elem)
            if result.get("success"):
                hover_results.append(result)
        detections["hover_results"] = hover_results
        print(f"Successfully tested {len(hover_results)} hover interactions")
        
        # Step 4: Detect popups
        print("Step 4: Detecting popups and modals...")
        popup_info = await scanner.detect_popups()
        detections["popup_info"] = popup_info
        print(f"Found {len(popup_info)} popup triggers")
        
        # Also use static analysis
        print("Step 5: Performing static analysis...")
        detector = ElementDetector()
        static_hover = detector.find_hover_elements(html)
        static_popups = detector.find_popup_triggers(html)
        
        # Merge results
        if not detections["hover_elements"]:
            detections["hover_elements"] = static_hover[:10]
        if not detections["popup_info"]:
            # Convert static popup triggers to popup_info format
            detections["popup_info"] = [
                {"trigger": trigger, "popup_detected": False}
                for trigger in static_popups[:5]
            ]
    
    # Step 6: Generate Gherkin scenarios
    print("\nStep 6: Generating Gherkin scenarios...")
    try:
        generator = GherkinGenerator(allow_fallback=True)
        gherkin_content = generator.generate_scenarios(detections)
    except Exception as e:
        print(f"Error with OpenAI API: {e}")
        print("Using fallback scenario generation...")
        # Create a generator without API key for fallback
        generator = GherkinGenerator(api_key=None, allow_fallback=True)
        gherkin_content = generator._generate_fallback_scenarios(detections)
    
    # Step 7: Save output
    print("Step 7: Saving output...")
    output_dir = ensure_output_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{sanitize_filename(url)}_{timestamp}.feature"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(gherkin_content)
    
    print(f"\n{'='*60}")
    print(f"✓ Successfully generated: {filepath}")
    print(f"{'='*60}\n")
    
    # Print preview
    print("Preview of generated scenarios:")
    print("-" * 60)
    lines = gherkin_content.split("\n")[:30]
    print("\n".join(lines))
    if len(gherkin_content.split("\n")) > 30:
        print(f"\n... ({len(gherkin_content.split('\n')) - 30} more lines)")
    print("-" * 60)
    
    return str(filepath)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI-Powered BDD Test Scenario Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main https://example.com
  python -m src.main https://nike.com --no-headless
  python -m src.main https://apple.com --headless
        """
    )
    
    parser.add_argument(
        "url",
        help="URL of the website to analyze"
    )
    
    parser.add_argument(
        "--no-headless",
        action="store_true",
        help="Run browser in visible mode (default: headless)"
    )
    
    args = parser.parse_args()
    
    # Validate URL
    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    
    # Run the main process
    try:
        filepath = asyncio.run(process_url(url, headless=not args.no_headless))
        print(f"\n✓ Complete! Feature file saved to: {filepath}")
        return 0
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user - cleaning up...")
        # Give a moment for cleanup
        try:
            asyncio.run(asyncio.sleep(0.5))
        except:
            pass
        return 1
    except asyncio.TimeoutError:
        print("\n\n⚠ Operation timed out")
        return 1
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

