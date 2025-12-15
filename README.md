# AI-Powered BDD Test Scenario Generator

An intelligent Python tool that automatically scans websites, detects hover elements and popups, and generates Gherkin test scenarios using AI.

## Features

- 🔍 **Dynamic Element Detection**: Automatically detects hoverable elements and popup triggers without hardcoded selectors
- 🤖 **AI-Powered Generation**: Uses OpenAI to generate human-readable Gherkin test scenarios
- 🌐 **Browser Automation**: Leverages Playwright for reliable browser interaction and state capture
- 📝 **Gherkin Output**: Generates properly formatted `.feature` files ready for BDD testing
- 🎯 **Smart Analysis**: Combines dynamic browser interaction with static DOM analysis

## Requirements

- Python 3.8+
- OpenAI API key
- Playwright browsers (installed automatically)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Gherkin-Test-Generator-By-GenAI
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers:**
   ```bash
   playwright install chromium
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

## Usage

### Basic Usage

```bash
python -m src.main https://example.com
```

### With Visible Browser

```bash
python -m src.main https://nike.com --no-headless
```

### Examples

```bash
# Test a simple website
python -m src.main https://example.com

# Test an e-commerce site
python -m src.main https://nike.com

# Test with visible browser for debugging
python -m src.main https://apple.com --no-headless
```

## How It Works

1. **Page Scanning**: Loads the target URL and captures the initial page state
2. **Element Detection**: Identifies hoverable elements using CSS selectors, event listeners, and DOM analysis
3. **Interaction Testing**: Simulates hover actions and captures what appears (dropdowns, tooltips, overlays)
4. **Popup Detection**: Finds and tests popup/modal triggers by clicking and monitoring for overlays
5. **Scenario Generation**: Uses OpenAI to interpret detected elements and generate Gherkin scenarios
6. **Output**: Saves generated scenarios to `output/` directory as `.feature` files

## Project Structure

```
Gherkin-Test-Generator-By-GenAI/
├── src/
│   ├── __init__.py
│   ├── main.py                 # CLI entry point
│   ├── browser_scanner.py      # Playwright browser automation
│   ├── element_detector.py     # Hover/popup detection logic
│   ├── gherkin_generator.py    # OpenAI integration for scenario generation
│   └── utils.py                # Helper functions
├── tests/
│   └── test_detector.py        # Unit tests
├── output/                     # Generated .feature files
├── .env.example                # Environment variable template
├── requirements.txt
├── README.md
└── .gitignore
```

## Output

The tool generates `.feature` files in the `output/` directory. Each file contains:

- **Feature description**: Context about what is being tested
- **Hover scenarios**: Test cases for hover-based interactions
- **Popup scenarios**: Test cases for popup/modal behavior
- **Given-When-Then steps**: Clear, executable test steps

### Sample Output

```gherkin
Feature: Automated Test Scenarios for Example Page
  As a QA engineer
  I want to test hover elements and popups
  So that I can ensure proper user interactions

  URL: https://example.com

  Scenario: Verify hover element reveals content
    Given I am on the "Example Page" page
    When I hover over the element with selector "#menu-item"
    Then the hover element should be visible
    And additional content should appear
    And the revealed content should be interactive

  Scenario: Verify popup/modal behavior
    Given I am on the "Example Page" page
    When I click on the element with selector ".popup-trigger"
    Then a popup or modal should appear
    And the popup should be visible and accessible
    And I should be able to close the popup
```

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `OPENAI_MODEL`: Model to use (default: `gpt-4`, can use `gpt-3.5-turbo`)

### Command Line Options

- `url`: The website URL to analyze (required)
- `--no-headless`: Run browser in visible mode for debugging

## Technical Details

### Browser Automation

Uses Playwright for:
- Reliable page loading and waiting
- Hover simulation
- Click interaction
- DOM state capture
- Modal/popup detection

### Element Detection

Combines multiple strategies:
- CSS selector analysis
- Event listener detection
- DOM attribute inspection
- Dynamic state comparison

### AI Generation

Uses OpenAI GPT models to:
- Interpret detected elements
- Generate natural language scenarios
- Create proper Gherkin syntax
- Ensure test scenarios are meaningful

## Limitations

- Requires OpenAI API access (costs apply)
- May not detect all hover elements on complex SPAs
- Some popups may require specific conditions to trigger
- Rate limits may apply for API usage

## Troubleshooting

### "OpenAI API key is required"
- Make sure you've created a `.env` file with your API key
- Check that the key is correctly formatted

### "Element not found" errors
- Some elements may be dynamically loaded
- Try running with `--no-headless` to see what's happening
- The tool will still generate scenarios based on detected elements

### Playwright browser issues
- Run `playwright install chromium` to ensure browsers are installed
- Check your internet connection for browser downloads

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

[Specify your license here]

## Demo Video

[Link to demo video showing the tool in action]

## Sample Output Files

See the `output/` directory for example `.feature` files generated from various websites.

