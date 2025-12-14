"""Element detection and analysis logic."""

from typing import Dict, List, Any
from bs4 import BeautifulSoup
import re


class ElementDetector:
    """Detects and analyzes hoverable elements and popups."""
    
    @staticmethod
    def find_hover_elements(html: str) -> List[Dict[str, Any]]:
        """
        Analyze HTML to find elements with hover behavior.
        
        Args:
            html: HTML content of the page
            
        Returns:
            List of hoverable element information
        """
        soup = BeautifulSoup(html, 'lxml')
        hover_elements = []
        
        # Find elements with hover-related attributes
        hover_selectors = [
            {'attr': 'onmouseover'},
            {'attr': 'onmouseenter'},
            {'attr': 'data-hover'},
            {'class': re.compile(r'hover|dropdown|menu', re.I)},
            {'role': 'button'},
            {'aria-haspopup': True}
        ]
        
        for selector_info in hover_selectors:
            if 'attr' in selector_info:
                elements = soup.find_all(attrs={selector_info['attr']: True})
            elif 'class' in selector_info:
                elements = soup.find_all(class_=selector_info['class'])
            else:
                elements = soup.find_all(attrs=selector_info)
            
            for elem in elements:
                if elem.name in ['script', 'style', 'meta', 'link']:
                    continue
                
                hover_elements.append({
                    'tag': elem.name,
                    'id': elem.get('id', ''),
                    'classes': elem.get('class', []),
                    'text': elem.get_text(strip=True)[:100],
                    'attributes': dict(elem.attrs)
                })
        
        # Deduplicate
        seen = set()
        unique_elements = []
        for elem in hover_elements:
            key = f"{elem['tag']}-{elem['id']}-{'-'.join(elem.get('classes', []))}"
            if key not in seen:
                seen.add(key)
                unique_elements.append(elem)
        
        return unique_elements[:20]  # Limit results
    
    @staticmethod
    def find_popup_triggers(html: str) -> List[Dict[str, Any]]:
        """
        Find elements that trigger popups or modals.
        
        Args:
            html: HTML content of the page
            
        Returns:
            List of popup trigger elements
        """
        soup = BeautifulSoup(html, 'lxml')
        popup_triggers = []
        
        # Find elements with popup-related attributes
        popup_patterns = [
            {'attr': 'data-toggle', 'value': 'modal'},
            {'attr': 'data-target', 'contains': 'modal'},
            {'class': re.compile(r'modal|popup|dialog|overlay', re.I)},
            {'attr': 'aria-haspopup', 'value': 'true'},
            {'attr': 'aria-haspopup', 'value': 'dialog'},
            {'onclick': re.compile(r'modal|popup|dialog|show|open', re.I)}
        ]
        
        for pattern in popup_patterns:
            if 'attr' in pattern:
                if 'value' in pattern:
                    elements = soup.find_all(attrs={pattern['attr']: pattern['value']})
                elif 'contains' in pattern:
                    elements = soup.find_all(attrs={pattern['attr']: re.compile(pattern['contains'], re.I)})
                else:
                    elements = soup.find_all(attrs={pattern['attr']: True})
            elif 'class' in pattern:
                elements = soup.find_all(class_=pattern['class'])
            elif 'onclick' in pattern:
                elements = soup.find_all(attrs={'onclick': pattern['onclick']})
            else:
                continue
            
            for elem in elements:
                if elem.name in ['script', 'style', 'meta', 'link']:
                    continue
                
                popup_triggers.append({
                    'tag': elem.name,
                    'id': elem.get('id', ''),
                    'classes': elem.get('class', []),
                    'text': elem.get_text(strip=True)[:100],
                    'attributes': dict(elem.attrs)
                })
        
        # Deduplicate
        seen = set()
        unique_triggers = []
        for trigger in popup_triggers:
            key = f"{trigger['tag']}-{trigger['id']}-{'-'.join(trigger.get('classes', []))}"
            if key not in seen:
                seen.add(key)
                unique_triggers.append(trigger)
        
        return unique_triggers[:10]  # Limit results
    
    @staticmethod
    def analyze_interaction(element: Dict[str, Any], interaction_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the results of an interaction with an element.
        
        Args:
            element: The element that was interacted with
            interaction_result: Results from the interaction
            
        Returns:
            Analysis of the interaction
        """
        analysis = {
            'element': element,
            'interaction_successful': interaction_result.get('success', False),
            'new_elements_appeared': len(interaction_result.get('new_elements', [])),
            'interaction_type': 'hover' if 'hover' in str(interaction_result).lower() else 'click'
        }
        
        if interaction_result.get('success'):
            new_elements = interaction_result.get('new_elements', [])
            if new_elements:
                analysis['revealed_content'] = [
                    {
                        'type': elem.get('tag', 'unknown'),
                        'text': elem.get('text', '')[:50],
                        'classes': elem.get('classes', [])
                    }
                    for elem in new_elements[:5]
                ]
        
        return analysis

