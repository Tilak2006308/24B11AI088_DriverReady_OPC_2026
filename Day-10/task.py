"""Day 10: a tiny read-only Flask API for inventory data."""
from flask import Flask, jsonify

app = Flask(__name__)
INVENTORY = [
    {"name": "Rice", "quantity": 18, "unit": "kg", "reorder_level": 20},
    {"name": "Cooking Oil", "quantity": 7, "unit": "litres", "reorder_level": 10},
]


@app.get("/api/inventory")
def inventory():
    return jsonify({"products": INVENTORY})


@app.get("/api/summary")
def summary():
    return jsonify({
        "product_count": len(INVENTORY),
        "low_stock_count": sum(p["quantity"] <= p["reorder_level"] for p in INVENTORY),
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5010, debug=False)
