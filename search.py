import time
from serpapi import GoogleSearch
from config import SERPAPI_KEY, DEFAULT_DELAY


def search_local_businesses(query: str, location: str, radius_meters: int = 5000) -> list[dict]:
    """
    Search for local businesses using SerpAPI Google Maps.

    Args:
        query: Business type (e.g., "plumbers", "restaurants")
        location: Address or location string
        radius_meters: Search radius in meters (default 5km)

    Returns:
        List of business dictionaries with name, address, phone
    """
    all_results = []
    start = 0

    while True:
        params = {
            "engine": "google_maps",
            "q": query,
            "ll": f"@{location}",  # Will be replaced with coordinates
            "type": "search",
            "api_key": SERPAPI_KEY,
            "start": start,
        }

        # First, geocode the location to get coordinates
        if start == 0:
            geo_params = {
                "engine": "google_maps",
                "q": f"{query} near {location}",
                "type": "search",
                "api_key": SERPAPI_KEY,
            }
            params = geo_params

        print(f"Searching page {start // 20 + 1}...")

        search = GoogleSearch(params)
        results = search.get_dict()

        local_results = results.get("local_results", [])

        if not local_results:
            print("No more results found.")
            break

        for business in local_results:
            parsed = {
                "name": business.get("title", "N/A"),
                "address": business.get("address", "N/A"),
                "phone": business.get("phone", "N/A"),
                "website": business.get("website", ""),
                "rating": business.get("rating", "N/A"),
                "reviews": business.get("reviews", "N/A"),
                "type": business.get("type", "N/A"),
            }
            all_results.append(parsed)
            print(f"  Found: {parsed['name']}")

        # Check if there are more pages
        if len(local_results) < 20:
            break

        start += 20

        # Rate limiting delay
        print(f"Waiting {DEFAULT_DELAY} seconds before next request...")
        time.sleep(DEFAULT_DELAY)

    return all_results


def search_with_coordinates(query: str, lat: float, lng: float, zoom: int = 14) -> list[dict]:
    """
    Search using exact coordinates.

    Args:
        query: Business type
        lat: Latitude
        lng: Longitude
        zoom: Map zoom level (higher = smaller area)
    """
    all_results = []
    start = 0

    while True:
        params = {
            "engine": "google_maps",
            "q": query,
            "ll": f"@{lat},{lng},{zoom}z",
            "type": "search",
            "api_key": SERPAPI_KEY,
            "start": start,
        }

        print(f"Searching page {start // 20 + 1}...")

        search = GoogleSearch(params)
        results = search.get_dict()

        local_results = results.get("local_results", [])

        if not local_results:
            break

        for business in local_results:
            parsed = {
                "name": business.get("title", "N/A"),
                "address": business.get("address", "N/A"),
                "phone": business.get("phone", "N/A"),
                "website": business.get("website", ""),
                "rating": business.get("rating", "N/A"),
                "reviews": business.get("reviews", "N/A"),
                "type": business.get("type", "N/A"),
            }
            all_results.append(parsed)
            print(f"  Found: {parsed['name']}")

        if len(local_results) < 20:
            break

        start += 20
        print(f"Waiting {DEFAULT_DELAY} seconds...")
        time.sleep(DEFAULT_DELAY)

    return all_results
