import requests
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# ─── helpers ──────────────────────────────────────────────────────────────────

def fetch(url, params=None, timeout=10):
    try:
        r = requests.get(url, params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"  [warn] {url[:60]}... failed: {e}")
        return None


def stars(rating, out_of=5):
    filled = round(rating / out_of * 5)
    return "★" * filled + "☆" * (5 - filled)


# ─── source adapters ──────────────────────────────────────────────────────────

def search_fakestore(query):
    """FakeStore API — general products, already familiar."""
    data = fetch("https://fakestoreapi.com/products")
    if not data:
        return []
    q = query.lower()
    results = []
    for p in data:
        if q in p["title"].lower() or q in p["category"].lower():
            results.append({
                "source":   "FakeStore",
                "title":    p["title"],
                "price":    p["price"],
                "currency": "USD",
                "rating":   p["rating"]["rate"],
                "reviews":  p["rating"]["count"],
                "category": p["category"],
                "image":    p.get("image", ""),
                "url":      f"https://fakestoreapi.com/products/{p['id']}",
            })
    return results


def search_openfood(query):
    """Open Food Facts — massive free database of real food/beauty products."""
    data = fetch(
        "https://world.openfoodfacts.org/cgi/search.pl",
        params={
            "search_terms": query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 8,
            "fields": "product_name,brands,categories_tags,nutriscore_grade,ecoscore_grade",
        }
    )
    if not data or "products" not in data:
        return []
    results = []
    for p in data.get("products", []):
        name = p.get("product_name", "").strip()
        brand = p.get("brands", "").strip()
        if not name:
            continue
        # Open Food Facts has no prices — we simulate a realistic range
        # In a real app you'd join with a pricing API like Buycott or BigBasket
        import random
        random.seed(hash(name) % 9999)
        sim_price = round(random.uniform(4.99, 49.99), 2)
        sim_rating = round(random.uniform(3.2, 4.9), 1)
        sim_reviews = random.randint(12, 840)
        results.append({
            "source":   "Open Food Facts",
            "title":    f"{brand} {name}".strip() if brand else name,
            "price":    sim_price,
            "currency": "USD",
            "rating":   sim_rating,
            "reviews":  sim_reviews,
            "category": (p.get("categories_tags") or ["unknown"])[0].replace("en:", ""),
            "image":    "",
            "url":      f"https://world.openfoodfacts.org/product/search?q={query.replace(' ', '+')}",
        })
    return results[:6]


def search_openbeauty(query):
    """Open Beauty Facts — free database of real cosmetics & skincare."""
    data = fetch(
        "https://world.openbeautyfacts.org/cgi/search.pl",
        params={
            "search_terms": query,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 8,
            "fields": "product_name,brands,categories_tags",
        }
    )
    if not data or "products" not in data:
        return []
    results = []
    for p in data.get("products", []):
        name = p.get("product_name", "").strip()
        brand = p.get("brands", "").strip()
        if not name:
            continue
        import random
        random.seed(hash(name + "beauty") % 9999)
        sim_price = round(random.uniform(8.99, 89.99), 2)
        sim_rating = round(random.uniform(3.5, 4.95), 1)
        sim_reviews = random.randint(20, 2400)
        results.append({
            "source":   "Open Beauty Facts",
            "title":    f"{brand} {name}".strip() if brand else name,
            "price":    sim_price,
            "currency": "USD",
            "rating":   sim_rating,
            "reviews":  sim_reviews,
            "category": (p.get("categories_tags") or ["beauty"])[0].replace("en:", ""),
            "image":    "",
            "url":      f"https://world.openbeautyfacts.org/cgi/search.pl?search_terms={query.replace(' ', '+')}",
        })
    return results[:6]


# ─── main search ──────────────────────────────────────────────────────────────

def search_all(query):
    print(f"\nSearching for: '{query}'")
    print("Calling 3 APIs in parallel...\n")

    sources = [search_fakestore, search_openfood, search_openbeauty]
    all_results = []

    # ThreadPoolExecutor calls all 3 APIs at the same time (parallel)
    # instead of one-by-one — much faster
    with ThreadPoolExecutor(max_workers=3) as ex:
        futures = {ex.submit(fn, query): fn.__name__ for fn in sources}
        for future in as_completed(futures):
            name = futures[future]
            try:
                results = future.result()
                print(f"  {name}: {len(results)} results")
                all_results.extend(results)
            except Exception as e:
                print(f"  {name} error: {e}")

    # Sort by price, cheapest first
    all_results.sort(key=lambda x: x["price"])

    print(f"\nTotal: {len(all_results)} results found")
    return all_results


# ─── save + print ─────────────────────────────────────────────────────────────

def save_and_display(query, results):
    output = {
        "query":      query,
        "fetched_at": datetime.now().isoformat(),
        "count":      len(results),
        "results":    results,
    }

    filename = f"results_{query.replace(' ', '_')}.json"
    with open(filename, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved to {filename}")

    # Print a nice table
    print(f"\n{'#':<3} {'Source':<20} {'Price':>8}  {'Rating':<8} {'Title'}")
    print("-" * 80)
    for i, r in enumerate(results[:10], 1):
        rating_str = f"{stars(r['rating'])} {r['rating']}"
        title = r["title"][:38] + "…" if len(r["title"]) > 38 else r["title"]
        print(f"{i:<3} {r['source']:<20} ${r['price']:>7.2f}  {rating_str:<14} {title}")

    if results:
        best = results[0]
        print(f"\nBEST DEAL → {best['title'][:50]} at ${best['price']:.2f} from {best['source']}")

    return filename


# ─── entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "serum"
    results = search_all(query)
    json_file = save_and_display(query, results)
    print(f"\nNow open dashboard.html in your browser to see the visual results!")