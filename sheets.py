import gspread
from google.oauth2.service_account import Credentials


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def get_sheets_client(credentials_path: str = "credentials.json") -> gspread.Client:
    """
    Authenticate and return a gspread client.

    Args:
        credentials_path: Path to service account JSON file
    """
    creds = Credentials.from_service_account_file(credentials_path, scopes=SCOPES)
    return gspread.authorize(creds)


def export_to_sheet(
    data: list[dict],
    sheet_id: str,
    credentials_path: str = "credentials.json",
    worksheet_name: str = "Leads",
) -> str:
    """
    Export business data to a Google Sheet.

    Args:
        data: List of business dictionaries
        sheet_id: Google Sheet ID (from URL)
        credentials_path: Path to service account JSON
        worksheet_name: Name of worksheet to create/update

    Returns:
        URL of the updated sheet
    """
    if not data:
        print("No data to export.")
        return ""

    client = get_sheets_client(credentials_path)
    spreadsheet = client.open_by_key(sheet_id)

    # Try to get existing worksheet or create new one
    try:
        worksheet = spreadsheet.worksheet(worksheet_name)
        worksheet.clear()
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=len(data) + 1, cols=6)

    # Prepare headers and rows
    headers = ["Name", "Address", "Phone", "Rating", "Reviews", "Type"]
    rows = [headers]

    for business in data:
        row = [
            business.get("name", ""),
            business.get("address", ""),
            business.get("phone", ""),
            str(business.get("rating", "")),
            str(business.get("reviews", "")),
            business.get("type", ""),
        ]
        rows.append(row)

    # Batch update for efficiency
    worksheet.update(rows, "A1")

    print(f"Exported {len(data)} businesses to sheet.")
    return spreadsheet.url


def create_new_sheet(
    data: list[dict],
    sheet_name: str,
    credentials_path: str = "credentials.json",
) -> str:
    """
    Create a new Google Sheet and export data to it.

    Args:
        data: List of business dictionaries
        sheet_name: Name for the new spreadsheet
        credentials_path: Path to service account JSON

    Returns:
        URL of the new sheet
    """
    if not data:
        print("No data to export.")
        return ""

    client = get_sheets_client(credentials_path)

    # Create new spreadsheet
    spreadsheet = client.create(sheet_name)

    # Get the first worksheet
    worksheet = spreadsheet.sheet1
    worksheet.update_title("Leads")

    # Prepare headers and rows
    headers = ["Name", "Address", "Phone", "Rating", "Reviews", "Type"]
    rows = [headers]

    for business in data:
        row = [
            business.get("name", ""),
            business.get("address", ""),
            business.get("phone", ""),
            str(business.get("rating", "")),
            str(business.get("reviews", "")),
            business.get("type", ""),
        ]
        rows.append(row)

    worksheet.update(rows, "A1")

    # Make it accessible (optional - share with yourself)
    print(f"Created new sheet: {spreadsheet.url}")
    print(f"Exported {len(data)} businesses.")

    return spreadsheet.url
