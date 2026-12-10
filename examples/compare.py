"""Price the same shopping list at Whole Foods Market (your store) and Trader Joe's and show which is cheaper.

Usage:
    RAPIDAPI_KEY=your-key python compare.py "oat milk 32 fl oz" "coffee 14 oz"
    RAPIDAPI_KEY=your-key python compare.py --postcode=10019 "oat milk 32 fl oz" "coffee 14 oz"
    RAPIDAPI_KEY=your-key python compare.py --storeId=10160 "oat milk 32 fl oz" "coffee 14 oz"

One call per item per store (2 items = 4 calls). Name the pack size ("32 fl oz", "14 oz", "1 lb"): only a product
with that size counts as a match ("32 FZ" and "32 Fl Oz" both count as 32 fl oz; fl oz and oz are kept apart),
and multipacks are skipped unless you ask for one, so the totals compare like with like.
A store that misses an item is left out of the ranking.
Whole Foods Market sets prices per store: --postcode (a ZIP code) or --storeId picks it; Trader Joe's has one
national price. Trader Joe's sells almost only its own brand, so name the product type, not a brand.
"""
import re
import sys

from search import has_size, label, search

STORES = ["whole-foods", "trader-joes"]
SIZE = re.compile(r"\d+(?:\.\d+)?\s*(?:fl\.?\s*oz|fz|oz|ounces?|lbs?|pounds?|ct|count|kg|g|ml|l)\b", re.I)
MULTIPACK = re.compile(r"\d+\s*x\s*\d+|\d+\s*pack\b", re.I)


def like_for_like(item, results):
    """The first result that carries every pack size named in the item."""
    sizes = SIZE.findall(item)
    for product in results:
        if product.get("price") is None:
            continue
        name = label(product)
        if MULTIPACK.search(name) and not MULTIPACK.search(item):
            continue
        if all(has_size(name, size) for size in sizes):
            return product
    return None


def main():
    items = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    where = {key: options[key] for key in ("postcode", "storeId") if options.get(key)}
    if not items:
        sys.exit(__doc__)
    totals = {store: 0.0 for store in STORES}
    missing = {store: 0 for store in STORES}
    used = None
    for item in items:
        print(f"\n{item}")
        for store in STORES:
            answer = search(store, item, limit=8, **(where if store == "whole-foods" else {}))
            used = answer.get("store") or used
            product = like_for_like(item, answer["results"])
            if not product:
                missing[store] += 1
                print(f"  {store:<12} no like-for-like match")
                continue
            totals[store] += product["price"]
            offer = f'  ({product["promotion"]})' if product.get("promotion") else ""
            print(f'  {store:<12} ${product["price"]:.2f}  {label(product)}{offer}')
    print(f"\nTotal ({len(items)} item{'' if len(items) == 1 else 's'})")
    complete = sorted((total, store) for store, total in totals.items() if not missing[store])
    for total, store in complete:
        print(f"  {store:<12} ${total:.2f}")
    for store in STORES:
        if missing[store]:
            print(f"  {store:<12} {missing[store]} item(s) not matched, left out")
    if used:
        print(f'  whole-foods prices are for {used["name"]} ({used["postcode"]}, storeId={used["id"]})')


if __name__ == "__main__":
    main()
