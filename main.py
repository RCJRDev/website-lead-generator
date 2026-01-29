#!/usr/bin/env python3
"""
Website Lead Generator

Searches for local businesses using SerpAPI, filters for those
without websites or with outdated websites, and exports to CSV/Excel.
"""

import argparse
import time
from search import search_local_businesses, search_with_coordinates
from analyze import filter_leads
from export import export_to_csv, export_to_excel
from config import DEFAULT_DELAY


def main():
    parser = argparse.ArgumentParser(
        description="Find local businesses without/outdated websites"
    )
    parser.add_argument(
        "query",
        help="Business type to search (e.g., 'plumbers', 'restaurants')",
    )
    parser.add_argument(
        "location",
        help="Location: address, city, or zip code (e.g., '90210' or 'Los Angeles, CA')",
    )
    parser.add_argument(
        "--output", "-o",
        help="Output filename (default: leads_[timestamp].csv)",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["csv", "excel"],
        default="csv",
        help="Output format (default: csv)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Export all businesses (don't filter by website status)",
    )
    parser.add_argument(
        "--no-website-only",
        action="store_true",
        help="Only include businesses with NO website",
    )
    parser.add_argument(
        "--outdated-only",
        action="store_true",
        help="Only include businesses with outdated websites",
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
        help=f"Delay between website checks in seconds (default: {DEFAULT_DELAY})",
    )

    args = parser.parse_args()

    print(f"\n{'='*50}")
    print(f"Searching for: {args.query}")
    print(f"Location: {args.location}")
    print(f"{'='*50}\n")

    # Perform search
    results = search_local_businesses(args.query, args.location)

    if not results:
        print("\nNo businesses found.")
        return

    print(f"\n{'='*50}")
    print(f"Found {len(results)} businesses")
    print(f"{'='*50}\n")

    # Filter by website status unless --all is specified
    if not args.all:
        print("Analyzing websites...\n")

        include_no_website = True
        include_outdated = True

        if args.no_website_only:
            include_no_website = True
            include_outdated = False
        elif args.outdated_only:
            include_no_website = False
            include_outdated = True

        # Add delay between website checks
        filtered = []
        for i, business in enumerate(results):
            if i > 0:
                time.sleep(args.delay)
            from analyze import analyze_website

            website = business.get("website", "")
            analysis = analyze_website(website)

            business["website_url"] = website if website else "None"
            business["website_score"] = analysis["score"]
            business["website_issues"] = "; ".join(analysis["issues"]) if analysis["issues"] else "None"

            print(f"{i+1}/{len(results)}: {business['name']} - Score: {analysis['score']}")

            if not analysis["has_website"] and include_no_website:
                business["lead_reason"] = "No website"
                filtered.append(business)
                print(f"  -> LEAD (no website)")
            elif analysis["has_website"] and analysis["score"] < args.max_score and include_outdated:
                business["lead_reason"] = "Outdated website"
                filtered.append(business)
                print(f"  -> LEAD (outdated: {', '.join(analysis['issues'][:3])})")

        results = filtered
        print(f"\n{'='*50}")
        print(f"Found {len(results)} qualified leads")
        print(f"{'='*50}\n")

    if not results:
        print("No leads found matching criteria.")
        return

    # Export results
    if args.format == "excel":
        filename = args.output or None
        if filename and not filename.endswith(".xlsx"):
            filename += ".xlsx"
        export_to_excel(results, filename)
    else:
        filename = args.output or None
        if filename and not filename.endswith(".csv"):
            filename += ".csv"
        export_to_csv(results, filename)


if __name__ == "__main__":
    main()
