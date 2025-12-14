# Quick Start Guide

## Prerequisites

1. Python 3.8 or higher
2. OpenAI API key

## Installation Steps

1. **Clone and navigate to the project:**
   ```bash
   cd GENAI-test
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers:**
   ```bash
   playwright install chromium
   ```

5. **Set up environment variables:**
   ```bash
   cp env.example .env
   ```
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

## Usage

### Basic Command

```bash
python -m src.main https://example.com
```

### Alternative: Using the runner script

```bash
python run.py https://example.com
```

### With visible browser (for debugging)

```bash
python -m src.main https://example.com --no-headless
```

## Output

Generated `.feature` files will be saved in the `output/` directory.

## Example Output

After running the tool, you'll find a file like `output_example.com.feature` containing Gherkin test scenarios.

## Troubleshooting

- **"OpenAI API key is required"**: Make sure your `.env` file exists and contains `OPENAI_API_KEY`
- **"Playwright browser not found"**: Run `playwright install chromium`
- **Import errors**: Make sure you're in the project root directory and have installed all requirements

