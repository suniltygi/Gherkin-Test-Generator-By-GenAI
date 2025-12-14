"""Unit tests for element detection."""

import pytest
from src.element_detector import ElementDetector


def test_find_hover_elements():
    """Test finding hover elements in HTML."""
    html = """
    <html>
        <body>
            <div class="dropdown-menu" onmouseover="showMenu()">
                <a href="#" id="menu-item">Menu</a>
            </div>
            <button class="hover-button" data-hover="tooltip">Hover me</button>
        </body>
    </html>
    """
    
    detector = ElementDetector()
    elements = detector.find_hover_elements(html)
    
    assert len(elements) > 0
    assert any('dropdown' in str(elem.get('classes', [])) for elem in elements)


def test_find_popup_triggers():
    """Test finding popup triggers in HTML."""
    html = """
    <html>
        <body>
            <button data-toggle="modal" data-target="#myModal">Open Modal</button>
            <div class="popup-trigger" aria-haspopup="true">Popup</div>
        </body>
    </html>
    """
    
    detector = ElementDetector()
    triggers = detector.find_popup_triggers(html)
    
    assert len(triggers) > 0
    assert any('modal' in str(trigger.get('attributes', {})) for trigger in triggers)


def test_analyze_interaction():
    """Test interaction analysis."""
    element = {
        'tag': 'button',
        'id': 'test-button',
        'classes': ['btn'],
        'text': 'Click me'
    }
    
    interaction_result = {
        'success': True,
        'new_elements': [
            {'tag': 'div', 'text': 'New content', 'classes': ['dropdown']}
        ]
    }
    
    detector = ElementDetector()
    analysis = detector.analyze_interaction(element, interaction_result)
    
    assert analysis['interaction_successful'] is True
    assert analysis['new_elements_appeared'] == 1
    assert len(analysis.get('revealed_content', [])) > 0

