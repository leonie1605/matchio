from flask import Flask, render_template, request

from checker import check_product, find_product


app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    barcode = ""
    profile = "nut allergy"
    product_name = ""
    result = ""
    reason = ""

    if request.method == "POST":
        barcode = request.form.get("barcode", "").strip()
        profile = request.form.get("profile", "")
        check = check_product(barcode, profile)
        product = find_product(barcode)
        product_name = product.get("name", "Unknown product") if product else "Unknown product"
        result = check["result"]
        reason = check["reason"]

    return render_template(
        "index.html",
        barcode=barcode,
        profile=profile,
        product_name=product_name,
        result=result,
        reason=reason,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
