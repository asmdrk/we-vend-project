from flask import Flask, request, render_template_string
import pandas as pd
from inventory_management import compute_sales_rate, flag_reorders, compute_order_qty

app = Flask(__name__)


HTML_FORM = """
<!doctype html>
<title>Inventory Reorder Calculator</title>
<h1>Upload stock.csv and sales.csv</h1>
<form action="/" method=post enctype=multipart/form-data>
  <p>Stock CSV: <input type=file name=stock_file>
  <p>Sales CSV: <input type=file name=sales_file>
  <p><input type=submit value=Upload>
</form>
{% if tables %}
  <h2>Reorder Recommendations</h2>
  {{ tables|safe }}
{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def upload_files():
    if request.method == "POST":
        stock_file = request.files.get("stock_file")
        sales_file = request.files.get("sales_file")

        if not stock_file or not sales_file:
            return render_template_string(HTML_FORM, tables="<p>Please upload both files</p>")

        stock_df = pd.read_csv(stock_file)
        sales_df = pd.read_csv(sales_file)

        rates_df = compute_sales_rate(sales_df)
        flagged_products = flag_reorders(stock_df, rates_df)

        # Only flagged rows
        reorder_df = flagged_products[flagged_products['reorder_flag']]
        result_df = compute_order_qty(reorder_df)

        table_html = result_df.to_html(index=False, classes="table table-striped")

        return render_template_string(HTML_FORM, tables=table_html)

    return render_template_string(HTML_FORM, tables=None)

if __name__ == "__main__":
    app.run(debug=True)