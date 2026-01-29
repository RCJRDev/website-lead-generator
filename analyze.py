import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re
from datetime import datetime


def analyze_website(url: str, timeout: int = 10) -> dict:
    """
    Analyze a website for signs of being outdated.

    Returns dict with:
        - has_website: bool
        - is_outdated: bool
        - issues: list of problems found
        - score: 0-100 (lower = more outdated)
    """
    result = {
        "url": url,
        "has_website": False,
        "is_outdated": False,
        "issues": [],
        "score": 100,
    }

    if not url or url == "N/A":
        result["has_website"] = False
        result["is_outdated"] = True
        result["issues"].append("No website")
        result["score"] = 0
        return result

    # Ensure URL has protocol
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        # Check HTTPS
        parsed = urlparse(url)
        if parsed.scheme == "http":
            result["issues"].append("No HTTPS")
            result["score"] -= 20

        # Fetch the page
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, timeout=timeout, headers=headers, allow_redirects=True)

        # Check if redirected to HTTPS
        if response.url.startswith("https://"):
            if "No HTTPS" in result["issues"]:
                result["issues"].remove("No HTTPS")
                result["score"] += 20

        result["has_website"] = True
        html = response.text
        soup = BeautifulSoup(html, "html.parser")

        # Check 1: Mobile viewport meta tag
        viewport = soup.find("meta", attrs={"name": "viewport"})
        if not viewport:
            result["issues"].append("No mobile viewport")
            result["score"] -= 25

        # Check 2: Copyright year in footer
        current_year = datetime.now().year
        copyright_pattern = r"©\s*(\d{4})|copyright\s*(\d{4})"
        copyright_matches = re.findall(copyright_pattern, html.lower())
        if copyright_matches:
            years = [int(y) for match in copyright_matches for y in match if y]
            if years:
                max_year = max(years)
                if max_year < current_year - 2:
                    result["issues"].append(f"Outdated copyright ({max_year})")
                    result["score"] -= 15

        # Check 3: Missing favicon
        favicon = soup.find("link", rel=lambda x: x and "icon" in x.lower() if x else False)
        if not favicon:
            result["issues"].append("No favicon")
            result["score"] -= 5

        # Check 4: Flash content (very outdated)
        if "flash" in html.lower() or soup.find("embed") or soup.find("object"):
            result["issues"].append("Uses Flash/embed")
            result["score"] -= 30

        # Check 5: Table-based layout (check for multiple nested tables)
        tables = soup.find_all("table")
        if len(tables) > 3:
            # Check if tables are for layout (not data)
            layout_tables = [t for t in tables if not t.find("th")]
            if len(layout_tables) > 2:
                result["issues"].append("Table-based layout")
                result["score"] -= 20

        # Check 6: Missing meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if not meta_desc:
            result["issues"].append("No meta description")
            result["score"] -= 10

        # Check 7: No SSL certificate (already checked via HTTPS)

        # Check 8: Very old jQuery version
        jquery_pattern = r"jquery[.-](\d+\.\d+)"
        jquery_matches = re.findall(jquery_pattern, html.lower())
        if jquery_matches:
            version = float(jquery_matches[0])
            if version < 2.0:
                result["issues"].append(f"Old jQuery ({jquery_matches[0]})")
                result["score"] -= 10

        # Check 9: Inline styles everywhere (poor practice)
        inline_styles = soup.find_all(style=True)
        if len(inline_styles) > 20:
            result["issues"].append("Excessive inline styles")
            result["score"] -= 5

        # Check 10: Missing Open Graph tags (social/SEO)
        og_tags = soup.find_all("meta", property=lambda x: x and x.startswith("og:") if x else False)
        if not og_tags:
            result["issues"].append("No Open Graph tags")
            result["score"] -= 5

        # Determine if outdated based on score
        result["score"] = max(0, result["score"])
        result["is_outdated"] = result["score"] < 60

    except requests.exceptions.SSLError:
        result["has_website"] = True
        result["issues"].append("SSL certificate error")
        result["score"] = 20
        result["is_outdated"] = True
    except requests.exceptions.Timeout:
        result["has_website"] = True
        result["issues"].append("Very slow (timeout)")
        result["score"] = 30
        result["is_outdated"] = True
    except requests.exceptions.ConnectionError:
        result["has_website"] = False
        result["issues"].append("Website unreachable")
        result["score"] = 0
        result["is_outdated"] = True
    except Exception as e:
        result["issues"].append(f"Error: {str(e)[:50]}")
        result["score"] = 50

    return result


def filter_leads(businesses: list[dict], include_no_website: bool = True,
                 include_outdated: bool = True, max_score: int = 60) -> list[dict]:
    """
    Filter businesses to only include those without websites or with outdated ones.

    Args:
        businesses: List of business dicts with 'website' key
        include_no_website: Include businesses with no website
        include_outdated: Include businesses with outdated websites
        max_score: Maximum score to be considered outdated (0-100)

    Returns:
        Filtered list with analysis results added
    """
    leads = []
    total = len(businesses)

    for i, business in enumerate(businesses, 1):
        print(f"Analyzing {i}/{total}: {business.get('name', 'Unknown')}...")

        website = business.get("website", "")
        analysis = analyze_website(website)

        # Add analysis to business dict
        business["website_url"] = website if website else "None"
        business["website_score"] = analysis["score"]
        business["website_issues"] = "; ".join(analysis["issues"]) if analysis["issues"] else "None"

        # Filter logic
        if not analysis["has_website"] and include_no_website:
            business["lead_reason"] = "No website"
            leads.append(business)
        elif analysis["has_website"] and analysis["is_outdated"] and include_outdated:
            business["lead_reason"] = "Outdated website"
            leads.append(business)

    return leads
