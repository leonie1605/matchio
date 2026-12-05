from flask import Flask, render_template_string, request

from checker import check_product, find_product


app = Flask(__name__)

TEMPLATE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Matchio</title>
  </head>
  <body>
    <main>
      <h1>Matchio</h1>
      <p><strong>Student prototype – not for real allergy decisions.</strong></p>
      <form method="post">
        <label for="profile">Profile</label>
        <select id="profile" name="profile">
          <option value="nut allergy" {% if profile == "nut allergy" %}selected{% endif %}>
            Nut allergy
          </option>
        </select>
        <label for="barcode">Barcode</label>
        <input id="barcode" name="barcode" type="text" value="{{ barcode }}" required>
        <button type="submit">Check product</button>
      </form>
      {% if result %}
        <section aria-live="polite">
          <h2>{{ product_name }}</h2>
          <p><strong>Result:</strong> {{ result }}</p>
          <p><strong>Reason:</strong> {{ reason }}</p>
        </section>
      {% endif %}
    </main>
  </body>
</html>
"""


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

    return render_template_string(
        TEMPLATE,
        barcode=barcode,
        profile=profile,
        product_name=product_name,
        result=result,
        reason=reason,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
