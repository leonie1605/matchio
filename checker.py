import json
from pathlib import Path


PRODUCTS_PATH = Path(__file__).parent / "data" / "products.json"


def find_product(barcode):
    with PRODUCTS_PATH.open(encoding="utf-8") as products_file:
        products = json.load(products_file)

    return next(
        (product for product in products if product.get("barcode") == barcode),
        None,
    )


def _contains_nut_tag(tags):
    nut_tags = ("en:nuts", "en:peanuts")
    return any(
        nut_tag in str(tag).lower()
        for tag in tags
        for nut_tag in nut_tags
    )


def check_product(barcode, profile):
    if profile != "nut allergy":
        return {
            "result": "cannot be verified",
            "reason": "This profile is not supported.",
        }

    product = find_product(barcode)
    if product is None:
        return {
            "result": "cannot be verified",
            "reason": "No product was found for this barcode.",
        }

    allergens = product.get("allergens")
    traces = product.get("traces")
    if not isinstance(allergens, list) or not isinstance(traces, list):
        return {
            "result": "cannot be verified",
            "reason": "No allergen data available for this product.",
        }

    if _contains_nut_tag(allergens):
        return {"result": "does not fit", "reason": "Contains nuts."}

    if _contains_nut_tag(traces):
        return {
            "result": "does not fit",
            "reason": "May contain nuts (listed in traces).",
        }

    if not allergens and not traces:
        return {
            "result": "cannot be verified",
            "reason": "No allergen data available for this product.",
        }

    return {
        "result": "fits",
        "reason": "No nuts are listed in the allergen or trace information.",
    }
