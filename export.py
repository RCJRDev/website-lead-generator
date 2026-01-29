import csv
from datetime import datetime


def export_to_csv(data: list[dict], filename: str = None) -> str:
    """
    Export business data to a CSV file.

    Args:
        data: List of business dictionaries
        filename: Output filename (auto-generated if not provided)

    Returns:
        Path to the created CSV file
    """
    if not data:
        print("No data to export.")
        return ""

    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"leads_{timestamp}.csv"

    # Determine headers based on data
    base_headers = ["Name", "Address", "Phone", "Rating", "Reviews", "Type"]
    lead_headers = ["Website URL", "Website Score", "Website Issues", "Lead Reason"]

    # Check if this is filtered lead data
    has_lead_data = "lead_reason" in data[0] if data else False
    headers = base_headers + lead_headers if has_lead_data else base_headers

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)

        for business in data:
            row = [
                business.get("name", ""),
                business.get("address", ""),
                business.get("phone", ""),
                business.get("rating", ""),
                business.get("reviews", ""),
                business.get("type", ""),
            ]
            if has_lead_data:
                row.extend([
                    business.get("website_url", ""),
                    business.get("website_score", ""),
                    business.get("website_issues", ""),
                    business.get("lead_reason", ""),
                ])
            writer.writerow(row)

    print(f"Exported {len(data)} businesses to {filename}")
    return filename


def export_to_excel(data: list[dict], filename: str = None) -> str:
    """
    Export business data to an Excel file.

    Requires: pip install openpyxl
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("Excel export requires openpyxl: pip install openpyxl")
        return export_to_csv(data, filename.replace(".xlsx", ".csv") if filename else None)

    if not data:
        print("No data to export.")
        return ""

    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"leads_{timestamp}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Leads"

    # Determine headers
    base_headers = ["Name", "Address", "Phone", "Rating", "Reviews", "Type"]
    lead_headers = ["Website URL", "Website Score", "Website Issues", "Lead Reason"]

    has_lead_data = "lead_reason" in data[0] if data else False
    headers = base_headers + lead_headers if has_lead_data else base_headers

    # Header styling
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # Data rows
    for row_num, business in enumerate(data, 2):
        ws.cell(row=row_num, column=1, value=business.get("name", ""))
        ws.cell(row=row_num, column=2, value=business.get("address", ""))
        ws.cell(row=row_num, column=3, value=business.get("phone", ""))
        ws.cell(row=row_num, column=4, value=business.get("rating", ""))
        ws.cell(row=row_num, column=5, value=business.get("reviews", ""))
        ws.cell(row=row_num, column=6, value=business.get("type", ""))

        if has_lead_data:
            ws.cell(row=row_num, column=7, value=business.get("website_url", ""))
            ws.cell(row=row_num, column=8, value=business.get("website_score", ""))
            ws.cell(row=row_num, column=9, value=business.get("website_issues", ""))
            ws.cell(row=row_num, column=10, value=business.get("lead_reason", ""))

            # Color code by lead reason
            if business.get("lead_reason") == "No website":
                fill = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
                for col in range(1, len(headers) + 1):
                    ws.cell(row=row_num, column=col).fill = fill
            elif business.get("lead_reason") == "Outdated website":
                fill = PatternFill(start_color="FFFFCC", end_color="FFFFCC", fill_type="solid")
                for col in range(1, len(headers) + 1):
                    ws.cell(row=row_num, column=col).fill = fill

    # Auto-adjust column widths
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[column].width = min(max_length + 2, 50)

    # Freeze header row
    ws.freeze_panes = "A2"

    wb.save(filename)
    print(f"Exported {len(data)} businesses to {filename}")
    return filename
