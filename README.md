# US Grocery Prices API: Whole Foods Market and Trader Joe's

A Whole Foods Market and Trader Joe's price API: live US grocery prices as clean JSON. Search **Whole Foods Market and Trader Joe's** by keyword and get the product name, price, pack size, image and more, in USD. Whole Foods Market prices are per store: pick a store with a ZIP code and get its sale prices, sale end dates and Amazon Prime member prices. Trader Joe's comes with national shelf prices, unit prices, categories and tags. One API, one key.

**[Get a free key on RapidAPI (50 calls a month)](https://rapidapi.com/highbrowfame/api/us-grocery-prices-api-whole-foods-market-trader-joe-s)** and run the examples below in two minutes.

This repository holds ready-to-run examples in Python, Node.js and curl: a product search with store choice by ZIP code, a sale and Prime-deal finder and a Whole Foods Market vs Trader Joe's price comparison.

## Quick start

```bash
curl --get "https://us-grocery-prices-api-whole-foods-market-trader-joe-s.p.rapidapi.com/grocery-us/search" \
  --data-urlencode "store=whole-foods" \
  --data-urlencode "query=organic milk" \
  --data-urlencode "postcode=10019" \
  --data-urlencode "limit=5" \
  -H "x-rapidapi-key: YOUR_KEY" \
  -H "x-rapidapi-host: us-grocery-prices-api-whole-foods-market-trader-joe-s.p.rapidapi.com"
```

| Parameter | Required | Meaning |
| --- | --- | --- |
| `store` | yes | `whole-foods` or `trader-joes` |
| `query` | yes | What you would type into the store's search box, e.g. `organic milk` |
| `limit` | no | Maximum products, 1 to 50 (default 20) |
| `onlySpecials` | no | `true` returns only products on sale or with a Prime member price. Do not use it for Trader Joe's: the answer is always empty there |
| `postcode` | no | Whole Foods Market only: a 5-digit US ZIP code, e.g. `10019`. Uses the store at that ZIP, or the nearest store if there is none |
| `storeId` | no | Whole Foods Market only: the 5-digit store id shown in `store` of an earlier answer, e.g. `10160`. Takes priority over `postcode` |

`GET /grocery-us/sites` lists the stores. One request is one call, whether it returns 1 product or 50.

## Python: search a store

[`examples/search.py`](examples/search.py), no dependencies:

```bash
RAPIDAPI_KEY=your-key python examples/search.py whole-foods "oat milk" --limit=3
```

```text
3 products for "oat milk" at whole-foods
  store: Whole Foods Market Columbus Circle, 10019 (storeId=10160)
  $7.29  Elmhurst Unsweetened Oat Milk 32 FZ
  $7.99  Edenesque Barista Blend Oat Milk 32 FZ
  $5.99  PlantStrong Unsweetened Oat Milk 32 FZ
  note: No storeId or postcode given: Whole Foods Market prices are for the default store, Whole Foods Market Columbus Circle (10 Columbus Circle, New York, NY 10019). Prices and sales differ per store: pass a ZIP code as postcode, or storeId.
```

Trader Joe's, with unit prices:

```bash
RAPIDAPI_KEY=your-key python examples/search.py trader-joes coffee --limit=3
```

```text
3 products for "coffee" at trader-joes
  $9.99  $0.71 / 1 Oz  Trader Joe's Pumpkin Spice Coffee 14 Oz
  $9.99  $0.71 / 1 Oz  Trader Joe's Autumn Maple Coffee 14 Oz
  $10.99  $0.92 / 1 Oz  Trader Joe's Ethiopia Guji Coffee 12 Oz
```

Both outputs are real answers from 9 December 2026. Node.js 18+ version: [`examples/search.mjs`](examples/search.mjs), same arguments, same output.

## Whole Foods Market: prices per store

Whole Foods Market sets its prices and sales store by store, so you choose the store. Pass a ZIP code:

```bash
RAPIDAPI_KEY=your-key python examples/search.py whole-foods "organic milk" --postcode=10019
```

The answer uses the store at that ZIP, or the nearest store if there is none, and names it in `store`. Keep the printed `storeId` and pass it next time (`--storeId=10160`); it takes priority over `postcode`.

## Sales and Prime member prices

`onlySpecials=true` returns only Whole Foods Market products on sale or with a Prime member price:

```bash
RAPIDAPI_KEY=your-key python examples/search.py whole-foods coffee --specials --postcode=10019
```

A sale price comes with the regular price in `wasPrice` and, when the store gives them, the dates of the sale. The script prints the sale text next to each product, e.g. "Sale $25.49, was $29.99, until 2026-12-15; Prime members $22.94" (a real answer from 9 December 2026). A Prime member price does not change `price`: it comes next to it in `memberPrice`, and `isOnSpecial` is `true`. Trader Joe's does not run sales, so it has no sale prices and no was-price.

## Whole Foods Market vs Trader Joe's: compare a shopping list

[`examples/compare.py`](examples/compare.py) prices the same list at your Whole Foods Market store and at Trader Joe's. It only counts a product that carries the pack size you named ("32 FZ" and "32 Fl Oz" both count as 32 fl oz), so the totals compare like with like:

```bash
RAPIDAPI_KEY=your-key python examples/compare.py --postcode=10019 "oat milk 32 fl oz" "coffee 14 oz"
```

It prints each item's match and price at both stores, then the totals, cheaper first; a store that misses an item is left out. Run it to see today's totals. Trader Joe's sells almost only its own brand, so name the product type ("peanut butter", "frozen pizza"), not a brand.

## What each product record holds

A real answer, shortened to two products: [`sample-response.json`](sample-response.json). `count` and `tookMs` are kept from the full answer of three products.

| Field | Meaning |
| --- | --- |
| `name`, `brand`, `packageSize` | Product name, brand and pack size ("per lb" for products sold by weight) |
| `price`, `currency` | Shelf price in USD |
| `wasPrice`, `savings`, `isOnSpecial` | Whole Foods Market: the regular price during a sale, the saving, and whether the product is on sale or has a Prime member price |
| `promotion` | Whole Foods Market: the sale and the Prime offer as one text. `null` for Trader Joe's |
| `memberPrice`, `memberProgram` | Whole Foods Market: the Amazon Prime member price, when there is one |
| `promoStartDate`, `promoEndDate` | Whole Foods Market: the dates of a sale, when the store gives them |
| `unitPrice`, `unitMeasure`, `unitPriceText` | Trader Joe's: price per ounce, pound or other unit, when the pack size is known. Whole Foods Market: only for products sold by weight (price per pound) |
| `soldByWeight`, `isLocal` | Whole Foods Market: sold by weight, and the store's "local" label |
| `department`, `category`, `tags`, `isNew` | Trader Joe's: where the product is filed, its labels, and whether it is new |
| `isAvailable` | Trader Joe's: availability |
| `sku` | Whole Foods Market: the product's ASIN (it can be `null`). Trader Joe's: its product number |
| `image`, `url` | Product image; product page (Whole Foods Market) |
| `storeId`, `storeName`, `storePostcode` | Whole Foods Market: the store the price is for, on every product |
| `store` (in each product), `scrapedAt` | The chain the product comes from, e.g. `whole-foods-us`, and when the price was read |

Every answer also has `count`, `problems` (why a search returned nothing, in plain words) and `notes`; Whole Foods Market answers add a top-level `store` with its `id`, `name`, `address` and `postcode`. A field the store does not provide comes back as `null` or is left out, so read fields with a default. The answer also carries a few fields the examples do not use (`input`, `inputType`, `position`, `isClubPrice`, `barcode`, `source`, `status`).

Per store:

- **Whole Foods Market**: prices and sales per store (default: Columbus Circle, New York). A sale price comes with the regular price in `wasPrice` and, when the store gives them, the dates of the sale; Amazon Prime member prices are in `memberPrice`. No barcode; `sku` holds the product's ASIN.
- **Trader Joe's**: national shelf prices with unit prices, categories and tags. No sale prices and no was-price (the chain does not run sales). No barcode and no product link.

## What people build with it

- Whole Foods Market sale and Prime-deal trackers for one ZIP code or many
- Basket and grocery-inflation trackers ("what does my weekly shop cost?")
- Price-drop alerts on Slack, Discord or e-mail
- AI shopping assistants and meal planners that need up-to-date shelf prices, not last year's

## Plans

| Plan | Price per month | Calls per month |
| --- | --- | --- |
| Basic | free | 50 |
| Pro | US$9.99 | 1,000 |
| Ultra | US$29.99 | 3,000 |
| Mega | US$99.99 | 10,000 |

**Pro** fits a daily tracker of 15 products at both chains (about 900 calls a month: 15 x 2 x 30). Figures as shown on the [pricing page](https://rapidapi.com/highbrowfame/api/us-grocery-prices-api-whole-foods-market-trader-joe-s/pricing) on 8 December 2026; the pricing page always has the current ones.

## Other countries

- **United Kingdom**: [UK Supermarket Prices API: Tesco, Sainsbury's, Asda, Morrisons](https://rapidapi.com/highbrowfame/api/uk-supermarket-prices-tesco-sainsburys-asda-morrisons), with [code examples](https://github.com/projectworks007/uk-supermarket-prices-api)
- **Australia**: [Australian Supermarket Prices API: Coles, Woolworths, ALDI](https://rapidapi.com/highbrowfame/api/australian-supermarket-prices-api-coles-woolworths-aldi), with [code examples](https://github.com/projectworks007/australian-supermarket-prices-api)
- **New Zealand**: [New Zealand Supermarket Prices API: Woolworths (Countdown), PAK'nSAVE, New World](https://rapidapi.com/highbrowfame/api/new-zealand-supermarket-prices-api-woolworths-countdown), with [code examples](https://github.com/projectworks007/new-zealand-supermarket-prices-api)
- **All four countries with one key**: [Grocery Prices API](https://rapidapi.com/highbrowfame/api/grocery-prices-api-tesco-coles-woolworths-asda-more)

## Guides

- [Track Trader Joe's and Whole Foods Market prices over time](https://projectworks007.github.io/grocery-prices-api/trader-joes-whole-foods-price-tracker-python.html): working code and real output
- Store pages with a real answer and code: [Whole Foods Market](https://projectworks007.github.io/grocery-prices-api/whole-foods-price-api.html), [Trader Joe's](https://projectworks007.github.io/grocery-prices-api/trader-joes-price-api.html)
- [Every store, field by field](https://projectworks007.github.io/grocery-prices-api/): a page per supermarket in all four countries

## FAQ

**Do I need an account with the stores?** No. One RapidAPI key covers both chains.

**How fresh are the prices?** Prices are fetched live when you call; `scrapedAt` on every product shows exactly when.

**Are Whole Foods Market prices the same in every store?** No, they are set per store. Pass `postcode` (a ZIP code) or `storeId`; the answer names the store it used.

**Can I search both stores in one call?** One store per call. `compare.py` shows how to loop over the two.

**A search returned nothing.** The answer's `problems` list says in plain words why. A `problems` entry with status `FAILED`, or a status of 500 or higher, means "try again later". Whole Foods Market searches are sometimes slow (half a minute or more), so set your client timeout to a minute or more.

**Something missing?** Open an issue here or use the Discussions tab on the RapidAPI page.

## Start now

**[Subscribe to the free plan on RapidAPI](https://rapidapi.com/highbrowfame/api/us-grocery-prices-api-whole-foods-market-trader-joe-s)**, copy your key, and run `examples/search.py`. Fifty calls a month cost nothing; the Pro plan covers a daily tracker of 15 products at both chains for US$9.99.

---

The example code is MIT licensed. This project is independent and is not affiliated with or endorsed by Whole Foods Market, Trader Joe's, Amazon or any brand named here. Maintained by highbrow_fame.
