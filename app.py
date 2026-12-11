import json
from pathlib import Path

from flask import Flask, render_template, request

from checker import check_product, find_product


app = Flask(__name__)
PRODUCTS_PATH = Path(__file__).parent / "data" / "products.json"


def _format_tags(product, key):
    if product is None:
        return "–"

    tags = product.get(key)
    if tags is None:
        return "–"
    if not isinstance(tags, list):
        return "–"
    if not tags:
        return "none listed"

    return ", ".join(str(tag).removeprefix("en:") for tag in tags)


@app.route("/", methods=["GET", "POST"])
def index():
    barcode = ""
    profile = "nut allergy"
    product_name = ""
    result = ""
    reason = ""
    allergens = "–"
    traces = "–"

    with PRODUCTS_PATH.open(encoding="utf-8") as products_file:
        products = json.load(products_file)
    example_products = [
        {"name": product["name"], "barcode": product["barcode"]}
        for product in products
    ]

    if request.method == "POST":
        barcode = request.form.get("barcode", "").strip()
        profile = request.form.get("profile", "")
        check = check_product(barcode, profile)
        product = find_product(barcode)
        product_name = product.get("name", "Unknown product") if product else "Unknown product"
        allergens = _format_tags(product, "allergens")
        traces = _format_tags(product, "traces")
        result = check["result"]
        reason = check["reason"]

    return render_template(
        "index.html",
        barcode=barcode,
        profile=profile,
        product_name=product_name,
        result=result,
        reason=reason,
        allergens=allergens,
        traces=traces,
        example_products=example_products,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
