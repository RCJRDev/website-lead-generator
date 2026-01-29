# Google Sheets Setup Instructions

## Step 1: Create a Google Cloud Project

1. Go to: https://console.cloud.google.com/
2. Click "Select a project" → "New Project"
3. Name it "Lead Generator" and click "Create"

## Step 2: Enable APIs

1. Go to: https://console.cloud.google.com/apis/library
2. Search and enable these APIs:
   - **Google Sheets API**
   - **Google Drive API**

## Step 3: Create Service Account

1. Go to: https://console.cloud.google.com/iam-admin/serviceaccounts
2. Click "Create Service Account"
3. Name: "lead-generator"
4. Click "Create and Continue"
5. Role: Select "Editor" (or "Owner" for full access)
6. Click "Done"

## Step 4: Download Credentials JSON

1. Click on your new service account
2. Go to "Keys" tab
3. Click "Add Key" → "Create new key"
4. Choose "JSON" format
5. Download the file
6. **Rename it to `credentials.json`**
7. **Move it to the project folder** (`Website Lead Generator/`)

## Step 5: Share Sheet with Service Account

The service account has its own email (looks like: `lead-generator@your-project.iam.gserviceaccount.com`)

**Option A: Use existing sheet**
1. Open your Google Sheet
2. Click "Share"
3. Paste the service account email
4. Give "Editor" access
5. Copy the Sheet ID from the URL:
   `https://docs.google.com/spreadsheets/d/[THIS_IS_THE_SHEET_ID]/edit`
6. Update `.env` with your Sheet ID

**Option B: Create new sheet automatically**
- Run with `--sheet-id new` flag (the app will create a new sheet)

## Usage Examples

```bash
# Install dependencies
pip install -r requirements.txt

# Search for plumbers near an address, export to existing sheet
python main.py "plumbers" "123 Main St, Los Angeles, CA"

# Create a new sheet with results
python main.py "restaurants" "Times Square, New York" --sheet-id new

# Search with specific coordinates
python main.py "dentists" "Chicago" --lat 41.8781 --lng -87.6298

# Use custom credentials file
python main.py "lawyers" "Miami, FL" --credentials /path/to/creds.json
```

## Troubleshooting

**"credentials.json not found"**
- Make sure you downloaded and renamed the JSON file correctly

**"Sheet not found"**
- Make sure you shared the sheet with the service account email

**"API not enabled"**
- Go back to Step 2 and enable both APIs

**"Rate limit exceeded"**
- The app has built-in delays, but SerpAPI free tier is 100 searches/month
