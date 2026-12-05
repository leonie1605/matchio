"""
Fetch about 20 real products from Open Food Facts and save them as a fixed JSON file.

Data source: Open Food Facts (https://world.openfoodfacts.org), licence: ODbL.
Run once:  python tools/fetch_products.py
Output:    data/products.json  and  data/SOURCE.md
The app itself never calls the internet; it only reads data/products.json.
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://world.openfoodfacts.org/api/v2/search"
HEADERS = {"User-Agent": "Matchio-StudentProject/0.1 (DHBW Mannheim, educational use)"}
FIELDS = ",".join([
    "code", "product_name", "product_name_de", "product_name_en", "brands",
    "ingredients_text", "ingredients_text_de", "ingredients_text_en",
    "allergens_tags", "traces_tags",
])
NUT_TAGS = {"en:nuts", "en:peanuts"}

# How many products we want per group (20 in total)
TARGETS = {
    "nuts_in_ingredients": 6,
    "nuts_only_in_traces": 5,
    "no_allergen_data": 3,
    "no_nut_conflict": 6,
}


def search(params, page_size=60):
    query = {"fields": FIELDS, "page_size": page_size, "countries_tags_en": "germany"}
    query.update(params)
    url = API + "?" + urllib.parse.urlencode(query)
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp).get("products", [])
        except Exception as error:  # network hiccup or server busy
            print(f"  retry {attempt + 1}/3 ({error})")
            time.sleep(10)
    return []


def name_of(p):
    return (p.get("product_name_de") or p.get("product_name_en") or p.get("product_name") or "").strip()


def ingredients_of(p):
    return (p.get("ingredients_text_de") or p.get("ingredients_text_en") or p.get("ingredients_text") or "").strip()


def group_of(p):
    allergens = set(p.get("allergens_tags") or [])
    traces = set(p.get("traces_tags") or [])
    has_ingredients = bool(ingredients_of(p))
    if not has_ingredients and not allergens and not traces:
        return "no_allergen_data"
    if not has_ingredients:
        return None  # half-filled data: skip, too ambiguous for our tests
    if allergens & NUT_TAGS:
        return "nuts_in_ingredients"
    if traces & NUT_TAGS:
        return "nuts_only_in_traces"
    return "no_nut_conflict"


def to_record(p):
    return {
        "barcode": p["code"],
        "name": name_of(p),
        "brand": (p.get("brands") or "").strip(),
        "ingredients": ingredients_of(p),
        "allergens": sorted(p.get("allergens_tags") or []),
        "traces": sorted(p.get("traces_tags") or []),
        "source_url": f"https://world.openfoodfacts.org/product/{p['code']}",
    }


def main():
    searches = [
        ("nuts_in_ingredients", {"allergens_tags": "en:nuts", "categories_tags_en": "spreads"}),
        ("nuts_in_ingredients", {"allergens_tags": "en:nuts"}),
        ("nuts_only_in_traces", {"traces_tags": "en:nuts", "categories_tags_en": "chocolates"}),
        ("nuts_only_in_traces", {"traces_tags": "en:nuts"}),
        ("no_allergen_data", {"states_tags": "en:ingredients-to-be-completed"}),
        ("no_nut_conflict", {"states_tags": "en:ingredients-completed", "categories_tags_en": "pastas"}),
        ("no_nut_conflict", {"states_tags": "en:ingredients-completed", "categories_tags_en": "dairies"}),
        ("no_nut_conflict", {"states_tags": "en:ingredients-completed"}),
        ("no_allergen_data", {"states_tags": "en:ingredients-to-be-completed", "page": 2}),
    ]

    chosen = {group: [] for group in TARGETS}
    seen = set()
    for wanted_group, params in searches:
        if len(chosen[wanted_group]) >= TARGETS[wanted_group]:
            continue
        print(f"Searching for '{wanted_group}' ...")
        for p in search(params):
            code = p.get("code")
            if not code or code in seen or not name_of(p):
                continue
            if group_of(p) != wanted_group:
                continue
            chosen[wanted_group].append(to_record(p))
            seen.add(code)
            if len(chosen[wanted_group]) >= TARGETS[wanted_group]:
                break
        time.sleep(7)  # Open Food Facts allows about 10 searches per minute

    products = [record for group in TARGETS for record in chosen[group]]

    Path("data").mkdir(exist_ok=True)
    Path("data/products.json").write_text(json.dumps(products, ensure_ascii=False, indent=2), encoding="utf-8")
    Path("data/SOURCE.md").write_text(
        "# Data source\n\n"
        "The products in `products.json` come from Open Food Facts "
        "(https://world.openfoodfacts.org), made available under the "
        "Open Database License (ODbL): https://opendatacommons.org/licenses/odbl/1-0/.\n"
        f"Fetched once on {time.strftime('%Y-%m-%d')} with `tools/fetch_products.py`. "
        "The app does not query the internet; it only reads this fixed file.\n",
        encoding="utf-8",
    )

    print("\nOverview (please check by hand):")
    for group in TARGETS:
        print(f"\n== {group}: {len(chosen[group])} of {TARGETS[group]}")
        for r in chosen[group]:
            nuts = sorted(set(r["allergens"] + r["traces"]) & NUT_TAGS)
            print(f"  {r['barcode']:>14}  {r['name'][:40]:<40}  nut tags: {', '.join(nuts) or '-'}")
    print(f"\nSaved {len(products)} products to data/products.json")


if __name__ == "__main__":
    main()
