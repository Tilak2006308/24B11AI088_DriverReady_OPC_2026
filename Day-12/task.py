"""Day 12: small capstone workflow for inventory review."""
INVENTORY = {
    "rice": {"quantity": 18, "unit": "kg", "unit_price": 55, "reorder_level": 20},
    "wheat flour": {"quantity": 42, "unit": "kg", "unit_price": 38, "reorder_level": 15},
    "cooking oil": {"quantity": 7, "unit": "litres", "unit_price": 125, "reorder_level": 10},
}


def summary():
    low = [name for name, item in INVENTORY.items() if item["quantity"] <= item["reorder_level"]]
    value = sum(item["quantity"] * item["unit_price"] for item in INVENTORY.values())
    return {"products": len(INVENTORY), "units": sum(x["quantity"] for x in INVENTORY.values()),
            "value": round(value, 2), "low_stock": low}


def stock_out(name, amount):
    item = INVENTORY.get(name.lower())
    if item is None:
        return "Unknown product."
    if not isinstance(amount, int) or amount <= 0:
        return "Enter a positive whole-number quantity."
    if amount > item["quantity"]:
        return "Insufficient stock; no change was made."
    item["quantity"] -= amount
    return f"Recorded {amount} {item['unit']} out of {name.title()}."


if __name__ == "__main__":
    print("Before:", summary())
    print(stock_out("rice", 3))
    print("After:", summary())
