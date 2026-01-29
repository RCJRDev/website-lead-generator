#!/usr/bin/env python3
"""
Batch search for multiple business categories in a location.
"""

import argparse
import time
from search import search_local_businesses
from analyze import analyze_website
from export import export_to_csv, export_to_excel
from config import DEFAULT_DELAY

# Common business categories to search
BUSINESS_CATEGORIES = [
    "restaurants",
    "plumbers",
    "electricians",
    "contractors",
    "roofers",
    "landscapers",
    "auto repair",
    "dentists",
    "lawyers",
    "accountants",
    "insurance agents",
    "real estate agents",
    "hair salons",
    "barber shops",
    "nail salons",
    "gyms",
    "yoga studios",
    "dry cleaners",
    "pet groomers",
    "veterinarians",
    "chiropractors",
    "physical therapists",
    "photographers",
    "florists",
    "bakeries",
    "coffee shops",
    "pizza",
    "delis",
    "liquor stores",
    "hardware stores",
    "car dealers",
    "tire shops",
    "locksmiths",
    "movers",
    "pest control",
    "cleaning services",
    "HVAC",
    "painters",
    "fencing contractors",
    "garage door services",
]


def batch_search(location: str, categories: list[str] = None,
                 delay: int = DEFAULT_DELAY, max_score: int = 60,
                 include_no_website: bool = True, include_outdated: bool = True) -> list[dict]:
    """
    Search multiple business categories and combine results.
    """
    if categories is None:
        categories = BUSINESS_CATEGORIES

    all_businesses = []
    seen_names = set()  # Deduplicate by name

    total_categories = len(categories)

    for i, category in enumerate(categories, 1):
        print(f"\n[{i}/{total_categories}] Searching: {category}")
        print("-" * 40)

        try:
            results = search_local_businesses(category, location)

            for business in results:
                # Deduplicate by name
                name = business.get("name", "").lower().strip()
                if name and name not in seen_names:
                    seen_names.add(name)
                    business["category_searched"] = category
                    all_businesses.append(business)

        except Exception as e:
            print(f"Error searching {category}: {e}")

        # Delay between category searches
        if i < total_categories:
            print(f"Waiting {delay} seconds before next category...")
            time.sleep(delay)

    print(f"\n{'='*50}")
    print(f"Total unique businesses found: {len(all_businesses)}")
    print(f"{'='*50}\n")

    return all_businesses


def filter_and_analyze(businesses: list[dict], delay: int = DEFAULT_DELAY,
                       max_score: int = 60, include_no_website: bool = True,
                       include_outdated: bool = True) -> list[dict]:
    """
    Analyze websites and filter for leads.
    """
    leads = []
    total = len(businesses)

    print("Analyzing websites for leads...\n")

    for i, business in enumerate(businesses, 1):
        if i > 1:
            time.sleep(delay)

        website = business.get("website", "")
        analysis = analyze_website(website)

        business["website_url"] = website if website else "None"
        business["website_score"] = analysis["score"]
        business["website_issues"] = "; ".join(analysis["issues"]) if analysis["issues"] else "None"

        status = f"{i}/{total}: {business['name'][:40]} - Score: {analysis['score']}"

        if not analysis["has_website"] and include_no_website:
            business["lead_reason"] = "No website"
            leads.append(business)
            print(f"{status} -> LEAD (no website)")
        elif analysis["has_website"] and analysis["score"] < max_score and include_outdated:
            business["lead_reason"] = "Outdated website"
            leads.append(business)
            print(f"{status} -> LEAD (outdated)")
        else:
            print(status)

    return leads


def main():
    parser = argparse.ArgumentParser(
        description="Batch search multiple business categories for leads"
    )
    parser.add_argument(
        "location",
        help="Location: address, city, or zip code",
    )
    parser.add_argument(
        "--output", "-o",
        default="leads_batch.csv",
        help="Output filename (default: leads_batch.csv)",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["csv", "excel"],
        default="csv",
        help="Output format (default: csv)",
    )
    parser.add_argument(
        "--categories", "-c",
        nargs="+",
        help="Specific categories to search (default: all common categories)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Export all businesses (don't filter by website status)",
    )
    parser.add_argument(
        "--max-score",
        type=int,
        default=60,
        help="Max website score to be considered outdated (0-100, default: 60)",
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=DEFAULT_DELAY,
        help=f"Delay between requests in seconds (default: {DEFAULT_DELAY})",
    )
    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List all default categories and exit",
    )

    args = parser.parse_args()

    if args.list_categories:
        print("Default business categories:")
        for i, cat in enumerate(BUSINESS_CATEGORIES, 1):
            print(f"  {i}. {cat}")
        return

    print(f"\n{'='*50}")
    print(f"BATCH LEAD GENERATOR")
    print(f"Location: {args.location}")
    print(f"Categories: {len(args.categories or BUSINESS_CATEGORIES)}")
    print(f"{'='*50}")

    # Step 1: Search all categories
    businesses = batch_search(
        args.location,
        categories=args.categories,
        delay=args.delay,
    )

    if not businesses:
        print("\nNo businesses found.")
        return

    # Step 2: Filter by website status
    if args.all:
        results = businesses
        for b in results:
            b["lead_reason"] = "N/A"
            b["website_url"] = b.get("website", "None") or "None"
            b["website_score"] = "N/A"
            b["website_issues"] = "N/A"
    else:
        results = filter_and_analyze(
            businesses,
            delay=args.delay,
            max_score=args.max_score,
        )

    print(f"\n{'='*50}")
    print(f"QUALIFIED LEADS: {len(results)}")
    print(f"{'='*50}\n")

    if not results:
        print("No leads found matching criteria.")
        return

    # Step 3: Export
    filename = args.output
    if args.format == "excel":
        if not filename.endswith(".xlsx"):
            filename = filename.replace(".csv", ".xlsx") if filename.endswith(".csv") else filename + ".xlsx"
        export_to_excel(results, filename)
    else:
        if not filename.endswith(".csv"):
            filename += ".csv"
        export_to_csv(results, filename)


if __name__ == "__main__":
    main()
