"""Utility functions for the BDD test generator."""

import json
import os
from pathlib import Path
from typing import Any, Dict


def ensure_output_dir() -> Path:
    """Ensure the output directory exists."""
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    return output_dir


def save_json(data: Dict[str, Any], filename: str) -> Path:
    """Save data to a JSON file in the output directory."""
    output_dir = ensure_output_dir()
    filepath = output_dir / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return filepath


def load_json(filename: str) -> Dict[str, Any]:
    """Load data from a JSON file in the output directory."""
    output_dir = Path("output")
    filepath = output_dir / filename
    if filepath.exists():
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def get_selector(element_info: Dict[str, Any]) -> str:
    """Generate a CSS selector from element information."""
    tag = element_info.get("tag", "")
    attrs = element_info.get("attributes", {})
    
    # Try ID first
    if "id" in attrs and attrs["id"]:
        return f"#{attrs['id']}"
    
    # Try class
    if "class" in attrs and attrs["class"]:
        classes = attrs["class"].split()
        if classes:
            return f".{'.'.join(classes)}"
    
    # Try data attributes
    for key, value in attrs.items():
        if key.startswith("data-") and value:
            return f"[{key}='{value}']"
    
    # Fallback to tag
    return tag or "element"


def sanitize_filename(url: str) -> str:
    """Convert URL to a safe filename."""
    # Remove protocol
    filename = url.replace("https://", "").replace("http://", "")
    # Replace invalid characters
    filename = "".join(c if c.isalnum() or c in ".-_" else "_" for c in filename)
    return filename[:100]  # Limit length

