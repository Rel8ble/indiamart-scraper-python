"""IndiaMART supplier shortlist: search IndiaMART by product keyword through the
rel8ble/indiamart-scraper actor on Apify, keep one row per supplier, score them on
verification and track record, and write indiamart_suppliers.csv.

Usage:
    APIFY_TOKEN=... python example.py "led lights" --cities Delhi Pune --max 200
    python example.py --from-json sample-output.json      # offline, no token
"""
import argparse
import collections
import csv
import json
import os
import statistics
import sys

FIELDS = [
    "score", "supplierName", "city", "state", "phone", "supplierTier",
    "trustSealVerified", "gstVerified", "gstNumber", "verifiedExporter",
    "yearsInBusiness", "yearsOnIndiaMart", "rating", "ratingCount",
    "legalStatus", "employees", "annualTurnover", "natureOfBusiness",
    "productName", "price", "priceUnit", "supplierIndiaMartUrl",
]


def fetch(args):
    from apify_client import ApifyClient

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN (Apify console > Settings > API & Integrations).")
    run_input = {
        "searchTerms": args.terms,
        "maxResultsPerSearch": args.max,
        "scrapeDetails": True,
        "uniqueSuppliers": True,
        "verifiedOnly": args.verified_only,
    }
    if args.cities:
        run_input["cities"] = args.cities
    client = ApifyClient(token)
    run = client.actor("rel8ble/indiamart-scraper").call(run_input=run_input)
    return list(client.dataset(run["defaultDatasetId"]).iterate_items())


def score(row):
    """Simple 0-10 trust score: verification badges plus track record."""
    s = 0
    s += 2 if row.get("trustSealVerified") else 0
    s += 2 if row.get("gstVerified") else 0
    s += 1 if row.get("verifiedExporter") else 0
    s += 1 if row.get("supplierTier") else 0
    s += 2 if (row.get("yearsInBusiness") or 0) >= 10 else 0
    s += 1 if (row.get("rating") or 0) >= 4 and (row.get("ratingCount") or 0) >= 20 else 0
    s += 1 if row.get("phone") else 0
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("terms", nargs="*", default=["led lights"])
    ap.add_argument("--cities", nargs="*")
    ap.add_argument("--max", type=int, default=100)
    ap.add_argument("--verified-only", action="store_true")
    ap.add_argument("--from-json", help="read a saved dataset instead of calling the API")
    ap.add_argument("--out", default="indiamart_suppliers.csv")
    args = ap.parse_args()

    if args.from_json:
        with open(args.from_json, encoding="utf-8") as f:
            items = json.load(f)
    else:
        items = fetch(args)

    # one row per supplier (the first product we saw from them)
    suppliers = {}
    for it in items:
        suppliers.setdefault(it.get("supplierId") or it.get("supplierName"), it)
    rows = sorted(suppliers.values(), key=lambda r: (-score(r), -(r.get("yearsInBusiness") or 0)))

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({**r, "score": score(r)})

    n = len(rows)
    pct = lambda k: f"{sum(1 for r in rows if r.get(k)) * 100 // max(n, 1)}%"
    print(f"{len(items)} listings -> {n} unique suppliers -> {args.out}")
    print(f"TrustSEAL {pct('trustSealVerified')} | GST verified {pct('gstVerified')} | "
          f"phone {pct('phone')} | Star/Leading tier {pct('supplierTier')}")
    years = [r["yearsInBusiness"] for r in rows if r.get("yearsInBusiness")]
    if years:
        print(f"years in business: median {statistics.median(years):g}, range {min(years)}-{max(years)}")
    print("by city:", ", ".join(f"{c} {k}" for c, k in collections.Counter(r.get("city") for r in rows).most_common(5)))
    print("\nTop 5 by score:")
    for r in rows[:5]:
        print(f"  {score(r):>2}/10  {r.get('supplierName')} ({r.get('city')}) "
              f"{r.get('yearsInBusiness') or '?'} yrs, {r.get('supplierTier') or 'no tier'}, "
              f"{r.get('annualTurnover') or 'turnover n/a'}")


if __name__ == "__main__":
    main()
