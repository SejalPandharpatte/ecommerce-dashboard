import json

# Add this to analyse.py after your product stats
import requests

rate_resp = requests.get(
    "https://open.er-api.com/v6/latest/USD",
    timeout=10
)


# Load what you already saved — no API call needed
with open("products.json") as f:
    data = json.load(f)

products = data["products"]

# 1. Average price
avg_price = sum(p["price"] for p in products) / len(products)
print(f"Avg price: ${avg_price:.2f}")

# 2. Group by category
categories = {}
for p in products:
    cat = p["category"]
    categories.setdefault(cat, []).append(p)

for cat, items in categories.items():
    avg = sum(i["price"] for i in items) / len(items)
    print(f"{cat}: {len(items)} products, avg ${avg:.2f}")

# 3. Top 3 by price
top3 = sorted(products, key=lambda p: p["price"], reverse=True)[:3]
for p in top3:
    print(f"${p['price']} — {p['title'][:40]}")

# 4. Best value (high rating, low price)
best = sorted(products, key=lambda p: p["rating"]["rate"] / p["price"], reverse=True)[0]
print(f"Best value: {best['title'][:40]} — ${best['price']}")

jpy_rate = rate_resp.json()["rates"]["JPY"]
print(f"1 USD = {jpy_rate:.1f} JPY")

# Now show every product in yen
for p in top3:
    yen = p["price"] * jpy_rate
    print(f"¥{yen:,.0f} — {p['title'][:35]}")