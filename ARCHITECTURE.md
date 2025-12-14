# Architecture Documentation

## System Overview

The AI-Powered BDD Test Generator is a modular Python application that automatically analyzes websites and generates Gherkin test scenarios for hover elements and popups.

## Component Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLI Interface                         │
│                   (src/main.py)                         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Main Orchestrator                          │
│         Coordinates all components                      │
└────┬──────────────────────┬─────────────────────────────┘
     │                      │
     ▼                      ▼
┌──────────────┐    ┌──────────────────┐
│   Browser    │    │   Element        │
│   Scanner    │    │   Detector       │
│              │    │                  │
│ Playwright   │    │ BeautifulSoup    │
│ Automation   │    │ Static Analysis  │
└──────┬───────┘    └────────┬─────────┘
       │                     │
       └──────────┬──────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Detection Data │
         │   (Dictionary)  │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │   Gherkin       │
         │   Generator     │
         │                 │
         │   OpenAI API    │
         │   (or Fallback) │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  .feature File  │
         │  (Gherkin)      │
         └─────────────────┘
```

## Component Details

### 1. Browser Scanner (`src/browser_scanner.py`)

**Purpose**: Handles all browser automation using Playwright.

**Key Responsibilities**:
- Launch and manage browser instances
- Navigate to target URLs
- Detect hoverable elements dynamically
- Simulate hover interactions
- Detect and test popup/modal behavior
- Capture DOM state changes

**Key Methods**:
- `scan_page(url)`: Main entry point for page scanning
- `detect_hoverable_elements()`: JavaScript-based detection of hoverable elements
- `simulate_hover(element_info)`: Hover simulation with state capture
- `detect_popups()`: Find and test popup triggers

**Technologies**: Playwright, asyncio

### 2. Element Detector (`src/element_detector.py`)

**Purpose**: Static analysis of HTML to find interactive elements.

**Key Responsibilities**:
- Parse HTML using BeautifulSoup
- Find elements with hover-related attributes
- Identify popup triggers in static HTML
- Analyze interaction results

**Key Methods**:
- `find_hover_elements(html)`: Static analysis for hover elements
- `find_popup_triggers(html)`: Find popup triggers in HTML
- `analyze_interaction(element, result)`: Analyze interaction outcomes

**Technologies**: BeautifulSoup4, lxml, regex

### 3. Gherkin Generator (`src/gherkin_generator.py`)

**Purpose**: Generate Gherkin test scenarios using AI or templates.

**Key Responsibilities**:
- Create prompts for OpenAI API
- Call OpenAI to generate scenarios
- Format output as proper Gherkin feature files
- Provide fallback template-based generation

**Key Methods**:
- `generate_scenarios(detections)`: Main generation function
- `_create_prompt(detections)`: Build OpenAI prompt
- `_generate_fallback_scenarios(detections)`: Template-based fallback
- `_format_as_feature(content, detections)`: Format as feature file

**Technologies**: OpenAI API, python-dotenv

### 4. Main Orchestrator (`src/main.py`)

**Purpose**: Coordinate all components and provide CLI interface.

**Key Responsibilities**:
- Parse command-line arguments
- Orchestrate the scanning workflow
- Combine dynamic and static detection results
- Save output files
- Provide user feedback

**Workflow**:
1. Load page with browser scanner
2. Detect hoverable elements (dynamic)
3. Test hover interactions
4. Detect popups (dynamic)
5. Perform static analysis (backup)
6. Generate Gherkin scenarios
7. Save to file

### 5. Utilities (`src/utils.py`)

**Purpose**: Helper functions for file operations and data handling.

**Key Functions**:
- `ensure_output_dir()`: Create output directory
- `save_json()` / `load_json()`: JSON file operations
- `get_selector()`: Generate CSS selectors
- `sanitize_filename()`: Convert URLs to safe filenames

## Data Flow

1. **Input**: URL string from user
2. **Page Loading**: Browser scanner loads page, captures HTML
3. **Dynamic Detection**: JavaScript execution finds hoverable elements
4. **Interaction Testing**: Hover actions simulated, state changes captured
5. **Popup Detection**: Click triggers tested, modals detected
6. **Static Analysis**: HTML parsed for additional elements
7. **Data Aggregation**: All detections combined into dictionary
8. **AI Generation**: OpenAI interprets data, generates scenarios
9. **Output**: Formatted Gherkin file saved to disk

## Error Handling

- **Missing API Key**: Falls back to template-based generation
- **Element Not Found**: Tries multiple selector strategies
- **Browser Errors**: Graceful error messages, cleanup
- **API Failures**: Automatic fallback to templates
- **Network Issues**: Timeout handling, retry logic

## Extension Points

The architecture supports easy extension:

1. **Additional Detectors**: Add new detection strategies in `element_detector.py`
2. **Alternative LLMs**: Replace OpenAI with other providers in `gherkin_generator.py`
3. **Output Formats**: Add new formatters beyond Gherkin
4. **Browser Options**: Extend `BrowserScanner` for additional browsers
5. **API Interface**: Add FastAPI wrapper for web service

## Performance Considerations

- Limits number of elements tested (top 5-20)
- Uses headless browser by default
- Caches DOM state for comparison
- Async operations for efficiency
- Timeout controls prevent hanging

## Security Considerations

- API keys stored in environment variables
- No hardcoded credentials
- Safe filename sanitization
- Input URL validation

