# E-commerce Analytics Dashboard

Python data pipeline that fetches live product data
from FakeStoreAPI and analyses pricing, categories,
and product rankings.

## What it does
- Fetches 20 live products from FakeStoreAPI
- Calculates average price, price range, ratings
- Groups products by category with revenue totals
- Ranks products by price, rating, and value score
- Converts prices to JPY using live exchange rates

## Tech used
Python · requests · JSON · REST APIs

## How to run
pip install requests
python fetch_data.py    # fetches and saves data
python analyse.py       # runs analysis