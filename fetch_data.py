import requests
import json
from datetime import datetime

def fetch_and_save():
    try:
        response = requests.get(
            "https://fakestoreapi.com/products",
            timeout=10
        )
        response.raise_for_status()
        products = response.json()

        # Add a timestamp so we know when data was fetched
        data = {
            "fetched_at": datetime.now().isoformat(),
            "count": len(products),
            "products": products
        }

        # Save to a JSON file
        with open("products.json", "w") as f:
            json.dump(data, f, indent=2)

        print(f"Saved {len(products)} products at {data['fetched_at']}")
        return products

    except Exception as e:
        print(f"Error: {e}")
        return []

fetch_and_save()