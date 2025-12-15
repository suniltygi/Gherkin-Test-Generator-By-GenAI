# Code Flow Documentation

This document describes the execution flow of the AI-Powered BDD Test Scenario Generator, detailing how code moves through the system from entry point to output.

## Table of Contents

1. [Entry Points](#entry-points)
2. [Main Execution Flow](#main-execution-flow)
3. [Component Interactions](#component-interactions)
4. [Data Flow](#data-flow)
5. [Detailed Function Call Sequence](#detailed-function-call-sequence)

---

## Entry Points

### 1. `run.py` (Simple Runner)

**Location**: `run.py`

**Purpose**: Simple command-line wrapper for quick execution

**Flow**:
```
run.py
  ├─> Validates URL argument
  ├─> Adds https:// if missing
  └─> Calls asyncio.run(process_url(url))
      └─> src/main.py::process_url()
```

**Key Code**:
```python
# Lines 17-22
url = sys.argv[1]
if not url.startswith(("http://", "https://")):
    url = "https://" + url
filepath = asyncio.run(process_url(url))
```

---

### 2. `src/main.py` (Main CLI Entry Point)

**Location**: `src/main.py`

**Purpose**: Full CLI interface with argument parsing

**Flow**:
```
src/main.py::main()
  ├─> argparse.ArgumentParser() - Parse CLI arguments
  ├─> Validates and normalizes URL
  └─> asyncio.run(process_url(url, headless=not args.no_headless))
      └─> src/main.py::process_url()
```

**Key Code**:
```python
# Lines 127-178
def main():
    parser = argparse.ArgumentParser(...)
    parser.add_argument("url", help="URL of the website to analyze")
    parser.add_argument("--no-headless", action="store_true", ...)
    args = parser.parse_args()
    filepath = asyncio.run(process_url(url, headless=not args.no_headless))
```

---

## Main Execution Flow

### High-Level Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    Entry Point                              │
│              (run.py or src/main.py)                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              src/main.py::process_url()                      │
│  • Initialize detections dictionary                          │
│  • Orchestrate all steps                                     │
└────┬─────────────────────────────────────────────────────────┘
     │
     ├─ Step 1: Page Scanning
     │  └─> BrowserScanner.scan_page()
     │
     ├─ Step 2: Detect Hoverable Elements
     │  └─> BrowserScanner.detect_hoverable_elements()
     │
     ├─ Step 3: Test Hover Interactions
     │  └─> BrowserScanner.simulate_hover() (for each element)
     │
     ├─ Step 4: Detect Popups
     │  └─> BrowserScanner.detect_popups()
     │
     ├─ Step 5: Static Analysis (Fallback)
     │  └─> ElementDetector.find_hover_elements()
     │  └─> ElementDetector.find_popup_triggers()
     │
     ├─ Step 6: Generate Gherkin Scenarios
     │  └─> GherkinGenerator.generate_scenarios()
     │
     └─ Step 7: Save Output
        └─> utils.ensure_output_dir()
        └─> utils.sanitize_filename()
        └─> Write to .feature file
```

---

## Component Interactions

### 1. BrowserScanner (`src/browser_scanner.py`)

**Context Manager Pattern**: Uses `async with` for resource management

**Initialization Flow**:
```
BrowserScanner.__init__()
  └─> Sets headless, timeout, initializes browser/page to None

BrowserScanner.__aenter__()
  ├─> async_playwright().start()
  ├─> playwright.chromium.launch(headless=self.headless)
  ├─> browser.new_context(viewport, user_agent)
  └─> context.new_page()
```

**Main Methods Flow**:

#### `scan_page(url)`
```
scan_page(url)
  ├─> page.goto(url, wait_until="networkidle")
  ├─> asyncio.sleep(2) - Wait for page stabilization
  ├─> page.title() - Get page title
  └─> _capture_page_state()
      └─> page.content() - Get HTML
      └─> Returns: {url, title, initial_elements: {html, url, viewport}}
```

#### `detect_hoverable_elements()`
```
detect_hoverable_elements()
  └─> page.evaluate() - Execute JavaScript in browser
      └─> JavaScript logic:
          ├─> Query all elements (document.querySelectorAll('*'))
          ├─> Check for hover indicators:
          │   ├─> cursor === 'pointer'
          │   ├─> onmouseover/onmouseenter handlers
          │   ├─> data-hover attribute
          │   ├─> Interactive elements (a, button, select, input)
          │   └─> Dropdown/menu class patterns
          ├─> Filter visible elements (rect.width > 0, etc.)
          └─> Return element info: {tag, id, classes, text, attributes, position, selector}
  ├─> Deduplicate elements
  └─> Return top 20 elements
```

#### `simulate_hover(element_info)`
```
simulate_hover(element_info)
  ├─> _capture_visible_elements() - Capture BEFORE state
  ├─> Find element using selector:
  │   ├─> Try: page.query_selector(selector)
  │   ├─> Fallback: query_selector("#id")
  │   ├─> Fallback: query_selector(".class")
  │   └─> Last resort: Find by tag + text content
  ├─> element.hover() - Simulate hover
  ├─> asyncio.sleep(0.5) - Wait for hover effects
  ├─> _capture_visible_elements() - Capture AFTER state
  ├─> _find_new_elements(before, after) - Compare states
  └─> Return: {success, before, after, new_elements, element}
```

#### `detect_popups()`
```
detect_popups()
  ├─> page.evaluate() - Find popup triggers
  │   └─> JavaScript logic:
  │       ├─> Query elements with:
  │       │   ├─> data-toggle="modal"
  │       │   ├─> data-target containing "modal"
  │       │   ├─> Classes: modal, popup, dialog, overlay
  │       │   └─> aria-haspopup="true" or "dialog"
  │       └─> Return trigger elements
  ├─> For each trigger (max 3):
  │   ├─> test_single_popup():
  │   │   ├─> _check_for_modals() - BEFORE state
  │   │   ├─> Find trigger element
  │   │   ├─> element.click() - Trigger popup
  │   │   ├─> asyncio.sleep(0.5) - Wait for popup
  │   │   ├─> _check_for_modals() - AFTER state
  │   │   ├─> Compare states to detect new modal
  │   │   └─> Close popup (try close button, then Escape key)
  │   └─> Collect results
  └─> Return: List of {trigger, popup_detected, popup_info}
```

#### `_check_for_modals()`
```
_check_for_modals()
  └─> page.evaluate() - JavaScript
      └─> Query: .modal, [role="dialog"], .popup, .overlay, [data-modal]
      └─> Filter visible modals
      └─> Return: {has_modal: bool, modals: [...]}
```

**Cleanup Flow**:
```
BrowserScanner.__aexit__()
  ├─> page.close()
  ├─> context.close()
  ├─> browser.close()
  └─> playwright.stop()
```

---

### 2. ElementDetector (`src/element_detector.py`)

**Purpose**: Static HTML analysis (fallback when dynamic detection fails)

**Methods Flow**:

#### `find_hover_elements(html)`
```
find_hover_elements(html)
  ├─> BeautifulSoup(html, 'lxml') - Parse HTML
  ├─> Search with multiple selectors:
  │   ├─> Elements with onmouseover attribute
  │   ├─> Elements with onmouseenter attribute
  │   ├─> Elements with data-hover attribute
  │   ├─> Elements with hover/dropdown/menu classes
  │   ├─> Elements with role="button"
  │   └─> Elements with aria-haspopup
  ├─> Filter out script, style, meta, link tags
  ├─> Extract: {tag, id, classes, text, attributes}
  ├─> Deduplicate
  └─> Return top 20 elements
```

#### `find_popup_triggers(html)`
```
find_popup_triggers(html)
  ├─> BeautifulSoup(html, 'lxml') - Parse HTML
  ├─> Search with patterns:
  │   ├─> data-toggle="modal"
  │   ├─> data-target containing "modal"
  │   ├─> Classes: modal, popup, dialog, overlay
  │   ├─> aria-haspopup="true" or "dialog"
  │   └─> onclick containing modal/popup/dialog/show/open
  ├─> Filter out script, style, meta, link tags
  ├─> Extract: {tag, id, classes, text, attributes}
  ├─> Deduplicate
  └─> Return top 10 triggers
```

---

### 3. GherkinGenerator (`src/gherkin_generator.py`)

**Initialization Flow**:
```
GherkinGenerator.__init__()
  ├─> Load API key from env or parameter
  ├─> Load model from env (default: "gpt-4")
  ├─> If API key exists:
  │   └─> OpenAI(api_key, timeout=60, max_retries=2)
  └─> If no API key and allow_fallback=True:
      └─> client = None (will use fallback)
```

**Generation Flow**:
```
generate_scenarios(detections)
  ├─> _create_prompt(detections) - Build OpenAI prompt
  ├─> If no client:
  │   └─> _generate_fallback_scenarios(detections)
  ├─> If client exists:
  │   ├─> client.chat.completions.create()
  │   │   ├─> model: gpt-4 (or configured)
  │   │   ├─> system: "You are a BDD test scenario expert..."
  │   │   ├─> user: prompt with detection details
  │   │   ├─> temperature: 0.7
  │   │   └─> max_tokens: 2000
  │   ├─> Extract response.choices[0].message.content
  │   └─> If not starting with "Feature:":
  │       └─> _format_as_feature(content, detections)
  └─> On error:
      └─> _generate_fallback_scenarios(detections)
```

#### `_create_prompt(detections)`
```
_create_prompt(detections)
  ├─> Extract: url, title, hover_elements, hover_results, popup_info
  ├─> Build prompt with:
  │   ├─> Website URL and title
  │   ├─> List of detected hover elements (top 5)
  │   ├─> Hover interaction results (top 3)
  │   ├─> Detected popups/modals (top 3)
  │   └─> Instructions for Gherkin format
  └─> Return formatted prompt string
```

#### `_generate_fallback_scenarios(detections)`
```
_generate_fallback_scenarios(detections)
  ├─> Extract: url, title, hover_elements, popup_info
  ├─> Build feature header:
  │   └─> Feature: Automated Test Scenarios for {title}
  │       └─> As a QA engineer...
  │       └─> URL: {url}
  ├─> If hover_elements exist:
  │   └─> Add hover scenario with Given-When-Then steps
  ├─> If popup_info exists:
  │   └─> Add popup scenario with Given-When-Then steps
  └─> Return complete feature file string
```

---

### 4. Utils (`src/utils.py`)

**Helper Functions**:

```
ensure_output_dir()
  └─> Path("output").mkdir(exist_ok=True)
  └─> Return Path object

sanitize_filename(url)
  ├─> Remove http:// or https://
  ├─> Replace invalid chars with "_"
  └─> Limit to 100 characters

get_selector(element_info)
  ├─> Try ID: "#{id}"
  ├─> Try class: ".{class}"
  ├─> Try data attribute: "[data-*='value']"
  └─> Fallback: tag name
```

---

## Data Flow

### Data Structure Evolution

```
1. Input: URL string
   │
   ▼
2. Initial Detection Dictionary (src/main.py::process_url)
   {
     "url": "https://example.com",
     "title": "",
     "hover_elements": [],
     "hover_results": [],
     "popup_info": []
   }
   │
   ▼
3. After Page Scan (BrowserScanner.scan_page)
   {
     "url": "https://example.com",
     "title": "Example Page",
     "hover_elements": [],
     "hover_results": [],
     "popup_info": []
   }
   │
   ▼
4. After Hover Detection (BrowserScanner.detect_hoverable_elements)
   {
     "hover_elements": [
       {
         "tag": "a",
         "id": "menu-item",
         "classes": ["nav-link", "dropdown"],
         "text": "Products",
         "attributes": {...},
         "position": {...},
         "selector": "#menu-item"
       },
       ...
     ]
   }
   │
   ▼
5. After Hover Testing (BrowserScanner.simulate_hover)
   {
     "hover_results": [
       {
         "success": true,
         "before": [...],
         "after": [...],
         "new_elements": [
           {
             "tag": "div",
             "id": "dropdown-menu",
             "classes": ["dropdown-menu"],
             "text": "Product 1, Product 2",
             "position": {...}
           }
         ],
         "element": {...}
       },
       ...
     ]
   }
   │
   ▼
6. After Popup Detection (BrowserScanner.detect_popups)
   {
     "popup_info": [
       {
         "trigger": {
           "tag": "button",
           "id": "open-modal",
           "classes": ["btn", "modal-trigger"],
           "text": "Open Modal",
           ...
         },
         "popup_detected": true,
         "popup_info": {
           "has_modal": true,
           "modals": [...]
         }
       },
       ...
     ]
   }
   │
   ▼
7. After Static Analysis (ElementDetector - if needed)
   {
     "hover_elements": [...],  // Merged if empty
     "popup_info": [...]       // Merged if empty
   }
   │
   ▼
8. Gherkin Generation (GherkinGenerator.generate_scenarios)
   └─> Input: Complete detections dictionary
   └─> Output: Gherkin feature file string
       │
       ▼
9. Final Output: .feature file
   Feature: Automated Test Scenarios for Example Page
   ...
```

---

## Detailed Function Call Sequence

### Complete Execution Trace

```
1. Entry Point
   run.py::__main__()
   OR
   src/main.py::main()
   │
   ▼
2. src/main.py::process_url(url, headless=True)
   │
   ├─> Initialize detections = {...}
   │
   ├─> Step 1: Page Scanning
   │   async with BrowserScanner(headless=headless) as scanner:
   │   │
   │   ├─> BrowserScanner.__aenter__()
   │   │   ├─> async_playwright().start()
   │   │   ├─> playwright.chromium.launch()
   │   │   ├─> browser.new_context()
   │   │   └─> context.new_page()
   │   │
   │   └─> scanner.scan_page(url)
   │       ├─> page.goto(url, wait_until="networkidle")
   │       ├─> asyncio.sleep(2)
   │       ├─> page.title()
   │       └─> _capture_page_state()
   │           └─> page.content()
   │
   ├─> Step 2: Detect Hoverable Elements
   │   scanner.detect_hoverable_elements()
   │   ├─> page.evaluate(JavaScript code)
   │   ├─> Filter and deduplicate
   │   └─> Return top 20 elements
   │
   ├─> Step 3: Test Hover Interactions
   │   For each element in hover_elements[:5]:
   │   │
   │   └─> scanner.simulate_hover(elem)
   │       ├─> _capture_visible_elements() - BEFORE
   │       ├─> Find element (multiple strategies)
   │       ├─> element.hover()
   │       ├─> asyncio.sleep(0.5)
   │       ├─> _capture_visible_elements() - AFTER
   │       └─> _find_new_elements(before, after)
   │
   ├─> Step 4: Detect Popups
   │   scanner.detect_popups()
   │   ├─> page.evaluate() - Find triggers
   │   └─> For each trigger[:3]:
   │       └─> test_single_popup()
   │           ├─> _check_for_modals() - BEFORE
   │           ├─> Find and click trigger
   │           ├─> asyncio.sleep(0.5)
   │           ├─> _check_for_modals() - AFTER
   │           └─> Close popup if opened
   │
   ├─> Step 5: Static Analysis (Fallback)
   │   detector = ElementDetector()
   │   ├─> detector.find_hover_elements(html)
   │   │   ├─> BeautifulSoup(html, 'lxml')
   │   │   └─> Search with multiple selectors
   │   │
   │   └─> detector.find_popup_triggers(html)
   │       ├─> BeautifulSoup(html, 'lxml')
   │       └─> Search with popup patterns
   │
   ├─> Merge static results if dynamic detection failed
   │
   └─> BrowserScanner.__aexit__()
       ├─> page.close()
       ├─> context.close()
       ├─> browser.close()
       └─> playwright.stop()

   ├─> Step 6: Generate Gherkin Scenarios
   │   generator = GherkinGenerator(allow_fallback=True)
   │   │
   │   └─> generator.generate_scenarios(detections)
   │       ├─> _create_prompt(detections)
   │       │   └─> Build prompt with detection details
   │       │
   │       ├─> If OpenAI client exists:
   │       │   └─> client.chat.completions.create(...)
   │       │       └─> Extract response content
   │       │
   │       └─> If no client or error:
   │           └─> _generate_fallback_scenarios(detections)
   │               └─> Build template-based scenarios
   │
   └─> Step 7: Save Output
       ├─> ensure_output_dir()
       │   └─> Path("output").mkdir(exist_ok=True)
       │
       ├─> sanitize_filename(url)
       │   └─> Convert URL to safe filename
       │
       └─> Write gherkin_content to file
           └─> output/{sanitized_filename}.feature
```

---

## Error Handling Flow

### Error Scenarios

1. **Missing API Key**
   ```
   GherkinGenerator.__init__()
   ├─> No API key found
   └─> If allow_fallback=True:
       └─> client = None
       └─> Will use _generate_fallback_scenarios()
   ```

2. **OpenAI API Failure**
   ```
   generate_scenarios()
   ├─> Try: client.chat.completions.create()
   ├─> Exception caught
   └─> Fallback: _generate_fallback_scenarios()
   ```

3. **Element Not Found**
   ```
   simulate_hover()
   ├─> Try: query_selector(selector)
   ├─> Try: query_selector("#id")
   ├─> Try: query_selector(".class")
   ├─> Try: Find by tag + text
   └─> If all fail: Return {success: False, error: "Element not found"}
   ```

4. **Browser Timeout**
   ```
   detect_popups()
   ├─> asyncio.wait_for(test_single_popup(), timeout=10.0)
   └─> TimeoutError caught
       └─> Continue to next trigger
   ```

5. **Page Load Failure**
   ```
   scan_page()
   ├─> page.goto(url, timeout=30000)
   └─> Exception caught in process_url()
       └─> Print error and exit
   ```

---

## Key Design Patterns

1. **Async Context Manager**: `BrowserScanner` uses `__aenter__` and `__aexit__` for resource management
2. **Fallback Strategy**: Multiple fallback mechanisms (static analysis, template generation)
3. **Progressive Element Finding**: Multiple selector strategies with fallbacks
4. **Timeout Protection**: Multiple timeout points to prevent hanging
5. **State Comparison**: Before/after state comparison for detecting changes

---

## Performance Considerations

1. **Limits**: 
   - Top 20 hoverable elements detected
   - Top 5 hover interactions tested
   - Top 3 popup triggers tested
   - Top 10 static popup triggers

2. **Timeouts**:
   - Page load: 30 seconds
   - Popup detection evaluation: 5 seconds
   - Single popup test: 10 seconds
   - Element click: 3 seconds
   - OpenAI API: 60 seconds

3. **Delays**:
   - Page stabilization: 2 seconds
   - Hover effect wait: 0.5 seconds
   - Popup appearance wait: 0.5 seconds

---

## Summary

The code flow follows a clear pipeline:
1. **Input** → URL from command line
2. **Browser Automation** → Playwright scans and interacts with page
3. **Detection** → Dynamic (JavaScript) + Static (HTML parsing)
4. **AI Generation** → OpenAI creates Gherkin scenarios (with fallback)
5. **Output** → Feature file saved to `output/` directory

Each step has error handling and fallback mechanisms to ensure robust operation.

