// Search Whole Foods Market or Trader Joe's from Node.js 18+ (no dependencies).
//
//   RAPIDAPI_KEY=your-key node search.mjs whole-foods "oat milk"
//   RAPIDAPI_KEY=your-key node search.mjs whole-foods "organic milk" --postcode=10019
//   RAPIDAPI_KEY=your-key node search.mjs trader-joes coffee
//
// Stores: whole-foods, trader-joes. Whole Foods Market sets prices per store: pass --postcode=10019 (a ZIP code)
// or --storeId=10160 (the id the answer prints). Free key (50 calls a month):
// https://rapidapi.com/highbrowfame/api/us-grocery-prices-api-whole-foods-market-trader-joe-s

const HOST = 'us-grocery-prices-api-whole-foods-market-trader-joe-s.p.rapidapi.com';
const BASE = `https://${HOST}`;

// storeOptions: { postcode: '10019' } or { storeId: '10160' } for Whole Foods Market.
export async function search(store, query, { limit = 10, onlySpecials = false, ...storeOptions } = {}) {
    const params = new URLSearchParams({ store, query, limit: String(limit), ...storeOptions });
    if (onlySpecials) params.set('onlySpecials', 'true');
    const response = await fetch(`${BASE}/grocery-us/search?${params}`, {
        headers: { 'x-rapidapi-key': process.env.RAPIDAPI_KEY, 'x-rapidapi-host': HOST },
        // Whole Foods Market answers can take half a minute or more, so keep the timeout generous.
        signal: AbortSignal.timeout(120_000),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}: ${await response.text()}`);
    return response.json(); // { site, store, count, results: [...], notes: [...], problems: [...] }
}

// Lower case, with US pack units written one way: "32 Fl Oz" and "32 FZ" -> "32 floz", "1 Pound" -> "1 lb".
const plain = (text) => text.toLowerCase()
    .replace(/\bfl\.?\s*oz\b|\bfz\b/g, 'floz')
    .replace(/\bounces?\b/g, 'oz')
    .replace(/\b(?:lbs|pounds?)\b/g, 'lb');

// Brand, name and pack size: both stores keep the brand and the pack size in fields of their own.
export function label(product) {
    let name = product.name;
    const brand = (product.brand ?? '').trim();
    if (brand && !name.toLowerCase().includes(brand.toLowerCase())) name = `${brand} ${name}`;
    const size = (product.packageSize ?? '').trim();
    const parts = plain(size).match(/[0-9.]+|[a-z]+/g) ?? [];
    if (!parts.length) return name;
    // The size as a whole token: "14 oz" is found in "Coffee 14 Oz", not in "14 Fl Oz".
    const token = new RegExp(`(?<![a-z0-9.])${parts.map((part) => part.replace('.', '[.]')).join(' *')}(?![a-z0-9])`);
    return token.test(plain(name)) ? name : `${name} ${size}`;
}

const args = process.argv.slice(2).filter((a) => !a.startsWith('--'));
if (args.length >= 2) {
    const [store, ...words] = args;
    const flags = process.argv.slice(2).filter((a) => a.startsWith('--') && a.includes('='));
    const { limit = 10, ...storeOptions } = Object.fromEntries(flags.map((a) => a.slice(2).split('=')));
    const query = words.join(' ');
    const answer = await search(store, query, { limit, onlySpecials: process.argv.includes('--specials'), ...storeOptions });
    console.log(`${answer.count} products for "${query}" at ${store}`);
    if (answer.store) console.log(`  store: ${answer.store.name}, ${answer.store.postcode} (storeId=${answer.store.id})`);
    for (const p of answer.results) {
        const price = p.price == null ? 'n/a' : `$${p.price.toFixed(2)}`;
        const was = p.price != null && p.wasPrice > p.price ? ` (was $${p.wasPrice.toFixed(2)})` : '';
        const unit = p.unitPriceText ? `  ${p.unitPriceText}` : '';
        const offer = p.promotion ? `  [${p.promotion}]` : '';
        console.log(`  ${price}${was}${unit}  ${label(p)}${offer}`);
    }
    for (const note of answer.notes ?? []) console.log('  note:', note);
    for (const problem of answer.problems ?? []) console.log('  problem:', problem.error);
}
