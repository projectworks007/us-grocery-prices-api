"""Search Whole Foods Market or Trader Joe's and print name, price, unit price and sale for each product.

Usage:
    RAPIDAPI_KEY=your-key python search.py whole-foods "oat milk"
    RAPIDAPI_KEY=your-key python search.py whole-foods "organic milk" --postcode=10019
    RAPIDAPI_KEY=your-key python search.py whole-foods coffee --specials --limit=5
    RAPIDAPI_KEY=your-key python search.py trader-joes coffee

Stores: whole-foods, trader-joes. Whole Foods Market sets prices per store: pass --postcode=10019 (a ZIP code)
or --storeId=10160 (the id the answer prints). Trader Joe's has one national price. No dependencies (Python 3.8+).
Free key (50 calls a month):
https://rapidapi.com/highbrowfame/api/us-grocery-prices-api-whole-foods-market-trader-joe-s
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

HOST = "us-grocery-prices-api-whole-foods-market-trader-joe-s.p.rapidapi.com"
BASE = "https://" + HOST


def search(store, query, limit=10, only_specials=False, **store_options):
    """Returns the API answer: {"site": ..., "store": {...}, "count": n, "results": [...], "notes": [...], "problems": [...]}.

    store_options: postcode="10019" or storeId="10160" for Whole Foods Market.
    """
    params = {"store": store, "query": query, "limit": limit}
    if only_specials:
        params["onlySpecials"] = "true"
    params.update({key: value for key, value in store_options.items() if value})
    request = urllib.request.Request(
        BASE + "/grocery-us/search?" + urllib.parse.urlencode(params),
        headers={"x-rapidapi-key": os.environ["RAPIDAPI_KEY"], "x-rapidapi-host": HOST},
    )
    # Whole Foods Market answers can take half a minute or more, so keep the timeout generous.
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def plain(text):
    """Lower case, with US pack units written one way: '32 Fl Oz' and '32 FZ' -> '32 floz', '1 Pound' -> '1 lb'."""
    text = text.lower()
    text = re.sub(r"\bfl\.?\s*oz\b|\bfz\b", "floz", text)
    text = re.sub(r"\bounces?\b", "oz", text)
    return re.sub(r"\b(?:lbs|pounds?)\b", "lb", text)


def has_size(name, size):
    """True when the name carries the pack size as a whole token: '14 oz' matches '14 Oz', not '14 Fl Oz' or '114 oz'."""
    parts = re.findall(r"[0-9.]+|[a-z]+", plain(size))
    pattern = r"(?<![a-z0-9.])" + r" *".join(re.escape(part) for part in parts) + r"(?![a-z0-9])"
    return bool(parts) and re.search(pattern, plain(name)) is not None


def label(product):
    """Brand, name and pack size: both stores keep the brand and the pack size in fields of their own."""
    name = product["name"]
    brand = (product.get("brand") or "").strip()
    if brand and brand.lower() not in name.lower():
        name = f"{brand} {name}"
    size = (product.get("packageSize") or "").strip()
    return name if not size or has_size(name, size) else f"{name} {size}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(args) < 2:
        sys.exit(__doc__)
    store, query = args[0], " ".join(args[1:])
    limit = int(options.pop("limit", 10))
    answer = search(store, query, limit=limit, only_specials="--specials" in sys.argv, **options)
    print(f'{answer["count"]} products for "{query}" at {store}')
    if answer.get("store"):
        s = answer["store"]
        print(f'  store: {s["name"]}, {s["postcode"]} (storeId={s["id"]})')
    for p in answer["results"]:
        price = f'${p["price"]:.2f}' if p.get("price") is not None else "n/a"
        was = f' (was ${p["wasPrice"]:.2f})' if p.get("price") is not None and (p.get("wasPrice") or 0) > p["price"] else ""
        unit = f'  {p["unitPriceText"]}' if p.get("unitPriceText") else ""
        offer = f'  [{p["promotion"]}]' if p.get("promotion") else ""
        print(f'  {price}{was}{unit}  {label(p)}{offer}')
    for note in answer.get("notes", []):
        print("  note:", note)
    for problem in answer.get("problems", []):
        print("  problem:", problem.get("error"))


if __name__ == "__main__":
    main()
