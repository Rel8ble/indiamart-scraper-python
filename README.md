# IndiaMART Scraper in Python: Indian B2B suppliers, phones, GSTIN and TrustSEAL as JSON / CSV

Scrape **IndiaMART**, India's largest B2B marketplace, from Python: search by product keyword (and optionally city), and get one clean JSON row per product and supplier with company name, phone, city, state, address, **GSTIN**, **TrustSEAL** / Star / Leading Supplier tier, rating, years in business, employees, annual turnover, legal status, price and specs. This repo shows how to call the [IndiaMART Scraper & API](https://apify.com/rel8ble/indiamart-scraper) on Apify with the official `apify-client`, plus a small **supplier shortlist** script (`example.py`) that dedupes suppliers, scores them on verification and track record, and writes a CSV.

> Disclosure: I built this actor; it's a paid tool on Apify ($0.60 per 1,000 results, supplier profile included, no start fee). Unofficial: not affiliated with or endorsed by IndiaMART.

## Why use it

- **Sourcing from India**: find manufacturers and exporters for a product, then filter to GST-verified, TrustSEAL suppliers with 10+ years in business.
- **B2B lead lists**: `uniqueSuppliers: true` gives one row per company with a phone number, city and turnover band.
- **Supplier vetting**: GSTIN, legal status (proprietor / LLP / Pvt Ltd), year established, employees and buyer rating side by side.
- **Price research**: unit prices in INR with the unit (Piece, Kg, Meter...) across hundreds of listings.
- No login and no browser: it reads the public category and product pages.

## Quick start (Python)

```bash
pip install "apify-client>=3"
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

run = client.actor("rel8ble/indiamart-scraper").call(run_input={
    "searchTerms": ["solar panel"],
    "cities": ["Ahmedabad", "Pune"],
    "maxResultsPerSearch": 100,
    "uniqueSuppliers": True,
    "gstVerifiedOnly": True,
    "minYearsInBusiness": 5,
})

for s in client.dataset(run.default_dataset_id).iterate_items():
    print(s["supplierName"], s["city"], s["phone"], s.get("gstNumber"), s.get("yearsInBusiness"))
```

Get your token in the Apify console under Settings > API & Integrations.

## Quick start (Node.js)

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/indiamart-scraper').call({
    searchTerms: ['yoga mat'],
    maxResultsPerSearch: 50,
    verifiedOnly: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'suppliers', items[0]);
```

## The supplier shortlist (`example.py`)

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>
python example.py "led lights" --cities Delhi Pune Bengaluru --max 200
# or offline on a dataset you already saved:
python example.py --from-json my-dataset.json
```

It keeps the first product of each supplier, gives every supplier a simple 0-10 score (TrustSEAL 2, GST verified 2, verified exporter 1, Star/Leading tier 1, 10+ years in business 2, rating 4+ with 20+ reviews 1, phone listed 1), sorts by it, and writes `indiamart_suppliers.csv`.

Real output on 100 `led lights` rows scraped 28 Oct 2026 (all-India page plus Bengaluru, Pune and Delhi city pages):

```text
100 listings -> 97 unique suppliers -> indiamart_suppliers.csv
TrustSEAL 56% | GST verified 95% | phone 81% | Star/Leading tier 36%
years in business: median 11, range 3-62
by city: Bengaluru 27, Pune 24, New Delhi 19, Delhi 7, Ahmedabad 7

Top 5 by score:
  10/10  Haryana General Industries (New Delhi) 53 yrs, Star Supplier, Rs. 2 - 5 Crore
  10/10  Lightron Industries Private Limited (Jaipur) 29 yrs, Leading Supplier, Rs. 10 - 25 Crore
  10/10  Ignite Electronics (Delhi) 21 yrs, Leading Supplier, Rs. 25 - 50 Crore
  10/10  D'Mak Energia Private Limited (Gandhinagar) 11 yrs, Leading Supplier, Rs. 5 - 10 Crore
   9/10  E Finite Impex (New Delhi) 26 yrs, Leading Supplier, Rs. 10 - 25 Crore
```

The score is a starting filter, not a verdict: always check the GSTIN on the GST portal and ask for samples before a first order.

## Sample output (one row, trimmed)

```json
{
  "searchTerm": "led lights",
  "productName": "LED SAPPHIRE BOLLARD Light, 25W",
  "priceText": "₹ 3,000/Piece",
  "price": 3000,
  "currency": "INR",
  "priceUnit": "Piece",
  "specifications": { "Wattage": "25W", "Material": "Aluminium", "IP Rating": "IP 65", "Brand": "Matador" },
  "supplierName": "Haryana General Industries",
  "supplierIndiaMartUrl": "https://www.indiamart.com/matadorlights/",
  "supplierWebsite": "https://www.matadorlights.com/",
  "city": "New Delhi",
  "state": "Delhi",
  "phone": "+917949357053",
  "supplierTier": "Star Supplier",
  "trustSealVerified": true,
  "gstVerified": true,
  "gstNumber": "07AAAFH3463Q1Z1",
  "verifiedExporter": true,
  "rating": 4.2,
  "ratingCount": 96,
  "yearEstablished": 1973,
  "yearsOnIndiaMart": 22,
  "legalStatus": "Partnership Firm",
  "natureOfBusiness": "Manufacturer",
  "employees": "26 to 50 People",
  "annualTurnover": "Rs. 2 - 5 Crore"
}
```

Fill rates on that 100-row sample: phone 82%, GSTIN 75%, years in business 67%, turnover 65%, price 71%, TrustSEAL flag / GST-verified flag / rating 100%.

## Main inputs

| Input | What it does |
|---|---|
| `searchTerms` | Product keywords as IndiaMART names its categories, e.g. `led lights`, `yoga mat`, `solar panel` |
| `maxResultsPerSearch` | Rows per keyword (default 20; 0 = everything reachable) |
| `cities` | Only these city pages, e.g. `["Delhi", "Ahmedabad"]` |
| `includeCityPages` | After the all-India page, read city pages too (default true) |
| `scrapeDetails` | Open product pages for GSTIN, address, employees, turnover, year established (default true) |
| `uniqueSuppliers` | One row per supplier: a lead list |
| `verifiedOnly` / `gstVerifiedOnly` | TrustSEAL / verified-exporter suppliers only, GST-verified only |
| `minYearsInBusiness`, `minYearsOnIndiaMart`, `minRating` | Track-record filters |
| `minPrice`, `maxPrice`, `onlyWithPrice` | Unit price filters in rupees |

## Price and limits

- **$0.60 per 1,000 results**, supplier profile included, no start fee. 1,000 suppliers cost about $0.60 plus platform usage.
- IndiaMART shows 28 products per category page without a login; city pages (up to 50 per keyword) are how the actor gets past that.
- Email addresses are not public on IndiaMART; phone is the listed business number.
- Runs use an Indian residential proxy by default because IndiaMART rate-limits datacenter IPs.
- Use the data for B2B sourcing and outreach in line with local law; don't republish sole proprietors' details in bulk.

[IndiaMART Scraper on Apify](https://apify.com/rel8ble/indiamart-scraper) · Related: [alibaba-product-scraper-python](https://github.com/Rel8ble/alibaba-product-scraper-python)

Need a custom scraper or a ready dataset? Hire me on Fiverr: https://www.fiverr.com/rel8ble
