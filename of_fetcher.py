import requests
from typing import Optional, Dict, Any

BASE_URL = "https://world.openfoodfacts.org"


def fetch_product_by_barcode_or_name(query: str) -> Optional[Dict[str, Any]]:
    if not query:
        return None

    # If numeric, treat as barcode
    try:
        if query.isdigit():
            url = f"{BASE_URL}/api/v0/product/{query}.json"
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            return resp.json()

        # Otherwise search by product name
        url = f"{BASE_URL}/cgi/search.pl"
        params = {"search_terms": query, "search_simple": 1, "action": "process", "json": 1, "page_size": 1}
        resp = requests.get(url, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        # The search endpoint returns products list
        if data.get("products"):
            # Simulate the same structure as product endpoint
            return {"status": 1, "product": data["products"][0]}
        return {"status": 0}
    except Exception:
        return None
