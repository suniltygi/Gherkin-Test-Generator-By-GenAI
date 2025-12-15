"""Gherkin scenario generation using OpenAI."""

import os
from typing import Dict, List, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class GherkinGenerator:
    """Generates Gherkin test scenarios using OpenAI."""
    
    def __init__(self, api_key: str = None, model: str = None, allow_fallback: bool = True):
        """
        Initialize the Gherkin generator.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model to use (defaults to OPENAI_MODEL env var or gpt-4)
            allow_fallback: If True, allows operation without API key using fallback
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.allow_fallback = allow_fallback
        
        if not self.api_key and not allow_fallback:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable.")
        
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4")
        if self.api_key:
            try:
                # Initialize OpenAI client with explicit configuration
                self.client = OpenAI(
                    api_key=self.api_key,
                    timeout=60.0,
                    max_retries=2
                )
            except Exception as e:
                print(f"Warning: Failed to initialize OpenAI client: {e}")
                if not allow_fallback:
                    raise
                self.client = None
        else:
            self.client = None
    
    def generate_scenarios(self, detections: Dict[str, Any]) -> str:
        """
        Generate Gherkin scenarios from detected elements.
        
        Args:
            detections: Dictionary containing detected hover elements and popups
            
        Returns:
            Formatted Gherkin feature file content
        """
        prompt = self._create_prompt(detections)
        
        # If no API key, use fallback
        if not self.client:
            return self._generate_fallback_scenarios(detections)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a BDD test scenario expert. Generate clear, concise Gherkin test scenarios for web UI interactions."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            gherkin_content = response.choices[0].message.content.strip()
            
            # Ensure it's properly formatted as a feature file
            if not gherkin_content.startswith("Feature:"):
                gherkin_content = self._format_as_feature(gherkin_content, detections)
            
            return gherkin_content
            
        except Exception as e:
            print(f"Error generating scenarios with OpenAI: {e}")
            print("Falling back to template-based generation...")
            # Fallback to template-based generation
            return self._generate_fallback_scenarios(detections)
    
    def _create_prompt(self, detections: Dict[str, Any]) -> str:
        """Create the prompt for OpenAI."""
        url = detections.get('url', 'Unknown URL')
        title = detections.get('title', 'Page')
        
        hover_elements = detections.get('hover_elements', [])
        hover_results = detections.get('hover_results', [])
        popup_info = detections.get('popup_info', [])
        
        prompt = f"""Generate Gherkin test scenarios for the website: {url} ({title})

Detected Hover Elements ({len(hover_elements)} found):
"""
        for i, elem in enumerate(hover_elements[:5], 1):
            prompt += f"""
{i}. Element: {elem.get('tag', 'unknown')} tag
   - ID: {elem.get('id', 'N/A')}
   - Classes: {', '.join(elem.get('classes', [])[:3])}
   - Text: {elem.get('text', '')[:50]}
"""
        
        if hover_results:
            prompt += "\nHover Interaction Results:\n"
            for result in hover_results[:3]:
                if result.get('success'):
                    new_elems = result.get('new_elements', [])
                    prompt += f"- Hover revealed {len(new_elems)} new elements\n"
        
        if popup_info:
            prompt += f"\nDetected Popups/Modals ({len(popup_info)} found):\n"
            for i, popup in enumerate(popup_info[:3], 1):
                trigger = popup.get('trigger', {})
                prompt += f"""
{i}. Popup Trigger: {trigger.get('tag', 'unknown')} tag
   - Text: {trigger.get('text', '')[:50]}
   - Classes: {', '.join(trigger.get('classes', [])[:3])}
"""
        
        prompt += """
Generate at least 2 Gherkin test scenarios:
1. One scenario for hover-based interactions (dropdowns, hover menus, tooltips)
2. One scenario for popup/modal behavior (if popups were detected)

Use clear, descriptive Given-When-Then steps. Include specific element selectors or text where relevant.
Format the output as a proper Gherkin feature file with:
- Feature: description
- Background: (if needed)
- Scenario: descriptions
- Given/When/Then steps

Be specific about what should be validated (visibility, clickability, content, etc.).
"""
        
        return prompt
    
    def _format_as_feature(self, content: str, detections: Dict[str, Any]) -> str:
        """Format content as a proper feature file."""
        url = detections.get('url', 'Unknown')
        title = detections.get('title', 'Page')
        
        if not content.startswith("Feature:"):
            feature_header = f"""Feature: Automated Test Scenarios for {title}
  As a QA engineer
  I want to test hover elements and popups
  So that I can ensure proper user interactions

  URL: {url}

"""
            return feature_header + content
        return content
    
    def _generate_fallback_scenarios(self, detections: Dict[str, Any]) -> str:
        """Generate basic scenarios if OpenAI fails."""
        url = detections.get('url', 'Unknown')
        title = detections.get('title', 'Page')
        
        hover_elements = detections.get('hover_elements', [])
        popup_info = detections.get('popup_info', [])
        
        feature = f"""Feature: Automated Test Scenarios for {title}
  As a QA engineer
  I want to test hover elements and popups
  So that I can ensure proper user interactions

  URL: {url}

"""
        
        # Hover scenario
        if hover_elements:
            elem = hover_elements[0]
            selector = f"#{elem['id']}" if elem.get('id') else f".{elem['classes'][0]}" if elem.get('classes') else elem['tag']
            
            feature += f"""
  Scenario: Verify hover element reveals content
    Given I am on the "{title}" page
    When I hover over the element with selector "{selector}"
    Then the hover element should be visible
    And additional content should appear
    And the revealed content should be interactive
"""
        
        # Popup scenario
        if popup_info:
            trigger = popup_info[0].get('trigger', {})
            selector = f"#{trigger['id']}" if trigger.get('id') else f".{trigger['classes'][0]}" if trigger.get('classes') else trigger['tag']
            
            feature += f"""
  Scenario: Verify popup/modal behavior
    Given I am on the "{title}" page
    When I click on the element with selector "{selector}"
    Then a popup or modal should appear
    And the popup should be visible and accessible
    And I should be able to close the popup
"""
        else:
            feature += """
  Scenario: Verify popup/modal behavior
    Given I am on the page
    When I interact with popup triggers
    Then any popups should display correctly
    And popups should be dismissible
"""
        
        return feature
    
    def format_gherkin(self, scenarios: List[str]) -> str:
        """
        Format a list of scenario strings into a feature file.
        
        Args:
            scenarios: List of scenario strings
            
        Returns:
            Formatted feature file content
        """
        return "\n\n".join(scenarios)

