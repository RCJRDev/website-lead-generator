# Website Lead Generator

A Python CLI tool that finds local businesses with missing or outdated websites, helping web developers and digital marketers identify potential clients.

## What It Does

This tool:
1. **Searches** for local businesses in any location using Google Maps data
2. **Analyzes** their websites for quality issues (outdated design, missing HTTPS, poor mobile support, etc.)
3. **Exports** qualified leads to CSV, Excel, or Google Sheets

Perfect for web developers, digital agencies, and marketers looking to find businesses that need website help.

## Features

- **Local Business Search** - Search any business type in any location
- **Website Quality Scoring** - Scores websites 0-100 based on 10 quality indicators
- **Smart Filtering** - Filter by no website, outdated websites, or custom score thresholds
- **Batch Search** - Search 40+ business categories at once
- **Multiple Export Formats** - CSV, Excel (color-coded), or Google Sheets

### Website Issues Detected

| Issue | Score Impact |
|-------|--------------|
| No HTTPS encryption | -20 |
| Missing mobile viewport | -25 |
| Outdated copyright year | -15 |
| Missing favicon | -5 |
| Flash/embed content | -30 |
| Table-based layout | -20 |
| Missing meta description | -10 |
| Old jQuery versions | -10 |
| Excessive inline styles | -5 |
| Missing Open Graph tags | -5 |

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/website-lead-generator.git
cd website-lead-generator

# Install dependencies
pip install -r requirements.txt
```

## Configuration

### Required: SerpAPI Key

1. Sign up at [SerpAPI](https://serpapi.com/)
2. Get your API key from the dashboard
3. Create a `.env` file:

```
SERPAPI_KEY=your_api_key_here
```

### Optional: Google Sheets Integration

1. Create a project at [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Google Sheets API and Google Drive API
3. Create a Service Account with Editor role
4. Download the credentials JSON and save as `credentials.json`
5. Add to `.env`:

```
GOOGLE_SHEET_ID=your_sheet_id_here
```

## Usage

### Basic Search

```bash
python main.py "plumbers" "Los Angeles, CA"
```

### Output Options

```bash
# Save to specific CSV file
python main.py "restaurants" "90210" --output my_leads.csv

# Export to Excel (color-coded)
python main.py "dentists" "Miami, FL" --format excel

# Export to Google Sheets
python main.py "lawyers" "Boston" --format sheets
```

### Filtering Options

```bash
# Only businesses with NO website
python main.py "contractors" "Chicago" --no-website-only

# Only businesses with outdated websites
python main.py "lawyers" "Boston" --outdated-only

# Custom score threshold (default is 60)
python main.py "accountants" "New York" --max-score 70

# Export all results (no filtering)
python main.py "electricians" "Seattle" --all
```

### Advanced Options

```bash
# Search with specific coordinates
python main.py "dentists" "Chicago" --lat 41.8781 --lng -87.6298

# Adjust rate limiting delay (seconds between requests)
python main.py "plumbers" "Austin" --delay 15

# Search multiple pages of results
python main.py "restaurants" "NYC" --pages 3
```

### Batch Search (Multiple Categories)

Search 40+ business categories at once:

```bash
# Search all default categories
python batch_search.py "Los Angeles, CA"

# Search specific categories
python batch_search.py "Austin" --categories restaurants electricians plumbers

# List all available categories
python batch_search.py --list-categories
```

## Example Output

| Name | Address | Phone | Rating | Website Score | Issues |
|------|---------|-------|--------|---------------|--------|
| Joe's Plumbing | 123 Main St, LA | (555) 123-4567 | 4.5 | 0 | No website |
| ABC Electric | 456 Oak Ave, LA | (555) 987-6543 | 4.2 | 45 | No HTTPS, outdated copyright, missing viewport |

## Project Structure

```
website-lead-generator/
├── main.py           # Single search entry point
├── batch_search.py   # Batch search (multiple categories)
├── search.py         # SerpAPI business search
├── analyze.py        # Website quality analysis
├── export.py         # CSV & Excel export
├── sheets.py         # Google Sheets integration
├── config.py         # Configuration settings
├── requirements.txt  # Python dependencies
└── SETUP.md          # Detailed setup instructions
```

## API Rate Limits

- SerpAPI free tier: 100 searches/month
- Built-in delays prevent rate limiting (default: 10 seconds between requests)
- The tool gracefully handles timeouts and connection errors

## License

MIT License
