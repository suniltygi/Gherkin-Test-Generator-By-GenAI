"""Browser automation and page scanning using Playwright."""

import asyncio
from typing import Dict, List, Any, Optional
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
import time


class BrowserScanner:
    """Handles browser automation and page scanning."""
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        self.page = await self.context.new_page()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
    
    async def scan_page(self, url: str) -> Dict[str, Any]:
        """
        Main scanning function that loads a page and captures its state.
        
        Args:
            url: The URL to scan
            
        Returns:
            Dictionary containing page metadata and initial state
        """
        print(f"Loading page: {url}")
        await self.page.goto(url, wait_until="networkidle", timeout=self.timeout)
        
        # Wait for page to stabilize
        await asyncio.sleep(2)
        
        # Capture initial page state
        page_info = {
            "url": url,
            "title": await self.page.title(),
            "initial_elements": await self._capture_page_state(),
            "timestamp": time.time()
        }
        
        return page_info
    
    async def _capture_page_state(self) -> Dict[str, Any]:
        """Capture the current state of the page."""
        return {
            "html": await self.page.content(),
            "url": self.page.url,
            "viewport": await self.page.viewport_size(),
        }
    
    async def detect_hoverable_elements(self) -> List[Dict[str, Any]]:
        """
        Detect elements that are likely hoverable.
        
        Returns:
            List of element information dictionaries
        """
        hoverable_elements = []
        
        # JavaScript to find hoverable elements
        elements = await self.page.evaluate("""
            () => {
                const hoverable = [];
                const allElements = document.querySelectorAll('*');
                
                allElements.forEach(el => {
                    const style = window.getComputedStyle(el);
                    const hasHover = style.getPropertyValue('cursor') === 'pointer' ||
                                   el.onmouseover !== null ||
                                   el.onmouseenter !== null ||
                                   el.getAttribute('data-hover') !== null;
                    
                    // Check for common hover patterns
                    const isInteractive = ['a', 'button', 'select', 'input'].includes(el.tagName.toLowerCase()) ||
                                         el.getAttribute('role') === 'button' ||
                                         el.getAttribute('role') === 'link' ||
                                         el.getAttribute('tabindex') !== null;
                    
                    // Check for dropdown/menu indicators
                    const hasDropdown = el.classList.toString().toLowerCase().includes('dropdown') ||
                                      el.classList.toString().toLowerCase().includes('menu') ||
                                      el.classList.toString().toLowerCase().includes('hover') ||
                                      el.getAttribute('aria-haspopup') !== null;
                    
                    if (hasHover || (isInteractive && hasDropdown)) {
                        const rect = el.getBoundingClientRect();
                        if (rect.width > 0 && rect.height > 0 && rect.top >= 0 && rect.left >= 0) {
                            hoverable.push({
                                tag: el.tagName.toLowerCase(),
                                id: el.id || '',
                                classes: Array.from(el.classList),
                                text: el.textContent?.trim().substring(0, 100) || '',
                                attributes: {
                                    'role': el.getAttribute('role') || '',
                                    'aria-haspopup': el.getAttribute('aria-haspopup') || '',
                                    'data-hover': el.getAttribute('data-hover') || '',
                                },
                                position: {
                                    x: rect.left,
                                    y: rect.top,
                                    width: rect.width,
                                    height: rect.height
                                },
                                selector: el.id ? `#${el.id}` : 
                                         el.className ? `.${Array.from(el.classList)[0]}` : 
                                         el.tagName.toLowerCase()
                            });
                        }
                    }
                });
                
                return hoverable;
            }
        """)
        
        # Filter and deduplicate
        seen = set()
        for elem in elements:
            key = f"{elem['tag']}-{elem.get('id', '')}-{'-'.join(elem.get('classes', [])[:2])}"
            if key not in seen:
                seen.add(key)
                hoverable_elements.append(elem)
        
        return hoverable_elements[:20]  # Limit to top 20 to avoid too many
    
    async def simulate_hover(self, element_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate hover on an element and capture what appears.
        
        Args:
            element_info: Dictionary containing element information
            
        Returns:
            Dictionary with hover results
        """
        selector = element_info.get('selector', '')
        if not selector:
            return {"success": False, "error": "No selector found"}
        
        try:
            # Capture state before hover
            before_state = await self._capture_visible_elements()
            
            # Try to find and hover the element
            try:
                element = await self.page.query_selector(selector)
                if not element:
                    # Try alternative selector
                    if element_info.get('id'):
                        element = await self.page.query_selector(f"#{element_info['id']}")
                    elif element_info.get('classes') and len(element_info['classes']) > 0:
                        element = await self.page.query_selector(f".{element_info['classes'][0]}")
                
                if not element:
                    # Last resort: try by tag and text content
                    tag = element_info.get('tag', '')
                    if tag:
                        all_elements = await self.page.query_selector_all(tag)
                        for el in all_elements[:10]:  # Check first 10
                            text = await el.inner_text()
                            if element_info.get('text', '')[:20] in text:
                                element = el
                                break
                
                if not element:
                    return {"success": False, "error": "Element not found"}
                
                await element.hover()
                await asyncio.sleep(0.5)  # Wait for hover effects
                
            except Exception as e:
                return {"success": False, "error": f"Hover failed: {str(e)}"}
            
            # Capture state after hover
            after_state = await self._capture_visible_elements()
            
            # Find new elements that appeared
            new_elements = self._find_new_elements(before_state, after_state)
            
            return {
                "success": True,
                "before": before_state,
                "after": after_state,
                "new_elements": new_elements,
                "element": element_info
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _capture_visible_elements(self) -> List[Dict[str, Any]]:
        """Capture currently visible interactive elements."""
        return await self.page.evaluate("""
            () => {
                const visible = [];
                const allElements = document.querySelectorAll('*');
                
                allElements.forEach(el => {
                    const style = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    
                    if (style.display !== 'none' && 
                        style.visibility !== 'hidden' && 
                        style.opacity !== '0' &&
                        rect.width > 0 && 
                        rect.height > 0 &&
                        (rect.top + rect.height) >= 0 &&
                        (rect.left + rect.width) >= 0) {
                        
                        const isInteractive = ['a', 'button', 'select', 'input'].includes(el.tagName.toLowerCase()) ||
                                             el.getAttribute('role') === 'button' ||
                                             el.getAttribute('role') === 'link';
                        
                        if (isInteractive || el.textContent?.trim().length > 0) {
                            visible.push({
                                tag: el.tagName.toLowerCase(),
                                id: el.id || '',
                                classes: Array.from(el.classList),
                                text: el.textContent?.trim().substring(0, 100) || '',
                                position: {
                                    x: rect.left,
                                    y: rect.top,
                                    width: rect.width,
                                    height: rect.height
                                }
                            });
                        }
                    }
                });
                
                return visible;
            }
        """)
    
    def _find_new_elements(self, before: List[Dict], after: List[Dict]) -> List[Dict]:
        """Find elements that appeared after hover."""
        before_keys = {f"{e['tag']}-{e.get('id', '')}-{e.get('text', '')[:20]}" for e in before}
        new_elements = []
        
        for elem in after:
            key = f"{elem['tag']}-{elem.get('id', '')}-{elem.get('text', '')[:20]}"
            if key not in before_keys:
                new_elements.append(elem)
        
        return new_elements
    
    async def detect_popups(self) -> List[Dict[str, Any]]:
        """
        Detect popup triggers and analyze popup behavior.
        
        Returns:
            List of popup-related information
        """
        popup_info = []
        
        # Find elements that might trigger popups
        popup_triggers = await self.page.evaluate("""
            () => {
                const triggers = [];
                const allElements = document.querySelectorAll('*');
                
                allElements.forEach(el => {
                    const hasPopup = el.getAttribute('data-toggle') === 'modal' ||
                                   el.getAttribute('data-target')?.includes('modal') ||
                                   el.classList.toString().toLowerCase().includes('modal') ||
                                   el.classList.toString().toLowerCase().includes('popup') ||
                                   el.classList.toString().toLowerCase().includes('dialog') ||
                                   el.getAttribute('aria-haspopup') === 'true' ||
                                   el.getAttribute('aria-haspopup') === 'dialog';
                    
                    if (hasPopup) {
                        const rect = el.getBoundingClientRect();
                        if (rect.width > 0 && rect.height > 0) {
                            triggers.push({
                                tag: el.tagName.toLowerCase(),
                                id: el.id || '',
                                classes: Array.from(el.classList),
                                text: el.textContent?.trim().substring(0, 100) || '',
                                attributes: {
                                    'data-toggle': el.getAttribute('data-toggle') || '',
                                    'data-target': el.getAttribute('data-target') || '',
                                    'aria-haspopup': el.getAttribute('aria-haspopup') || '',
                                },
                                position: {
                                    x: rect.left,
                                    y: rect.top,
                                    width: rect.width,
                                    height: rect.height
                                },
                                selector: el.id ? `#${el.id}` : 
                                         el.className ? `.${Array.from(el.classList)[0]}` : 
                                         el.tagName.toLowerCase()
                            });
                        }
                    }
                });
                
                return triggers;
            }
        """)
        
        # Test each trigger by clicking and checking for modals
        for trigger in popup_triggers[:5]:  # Limit to 5 to avoid too many
            try:
                before_state = await self._check_for_modals()
                
                selector = trigger.get('selector', '')
                element = await self.page.query_selector(selector)
                
                if element:
                    await element.click()
                    await asyncio.sleep(1)  # Wait for popup to appear
                    
                    after_state = await self._check_for_modals()
                    
                    if after_state['has_modal'] and not before_state['has_modal']:
                        popup_info.append({
                            "trigger": trigger,
                            "popup_detected": True,
                            "popup_info": after_state
                        })
                    
                    # Close the popup if it opened
                    if after_state['has_modal']:
                        # Try common close methods
                        close_selectors = [
                            '[aria-label="Close"]',
                            '.close',
                            '.modal-close',
                            '[data-dismiss="modal"]',
                            'button[aria-label*="close" i]'
                        ]
                        for close_sel in close_selectors:
                            close_btn = await self.page.query_selector(close_sel)
                            if close_btn:
                                await close_btn.click()
                                await asyncio.sleep(0.5)
                                break
                        else:
                            # Press Escape as fallback
                            await self.page.keyboard.press("Escape")
                            await asyncio.sleep(0.5)
                
            except Exception as e:
                print(f"Error testing popup trigger: {e}")
                continue
        
        return popup_info
    
    async def _check_for_modals(self) -> Dict[str, Any]:
        """Check if there are any modals or popups currently visible."""
        return await self.page.evaluate("""
            () => {
                const modals = document.querySelectorAll('.modal, [role="dialog"], .popup, .overlay, [data-modal]');
                const visibleModals = [];
                
                modals.forEach(modal => {
                    const style = window.getComputedStyle(modal);
                    const rect = modal.getBoundingClientRect();
                    
                    if (style.display !== 'none' && 
                        style.visibility !== 'hidden' && 
                        style.opacity !== '0' &&
                        rect.width > 0 && 
                        rect.height > 0) {
                        
                        visibleModals.push({
                            tag: modal.tagName.toLowerCase(),
                            id: modal.id || '',
                            classes: Array.from(modal.classList),
                            text: modal.textContent?.trim().substring(0, 200) || '',
                            role: modal.getAttribute('role') || ''
                        });
                    }
                });
                
                return {
                    has_modal: visibleModals.length > 0,
                    modals: visibleModals
                };
            }
        """)

