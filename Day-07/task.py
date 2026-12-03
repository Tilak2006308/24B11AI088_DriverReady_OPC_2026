"""Day 07: route intents to explicit inventory tools."""

INVENTORY = {"rice": {"quantity": 18, "reorder_level": 20, "unit": "kg"},
             "cooking oil": {"quantity": 7, "reorder_level": 10, "unit": "litres"}}


def low_stock_items():
    return [name for name, item in INVENTORY.items() if item["quantity"] <= item["reorder_level"]]


def product_stock(name):
    item = INVENTORY.get(name.lower())
    return None if item is None else {"product": name.title(), **item}


TOOLS = {"low_stock": low_stock_items, "stock_query": product_stock}


def route(intent, argument=None):
    tool = TOOLS.get(intent)
    if tool is None:
        return {"message": "This request needs clarification or an explicit stock form."}
    return tool() if argument is None else tool(argument)


if __name__ == "__main__":
    print("Low stock:", route("low_stock"))
    print("Rice:", route("stock_query", "rice"))
    print("Stock-out request:", route("stock_out", {"product": "rice", "quantity": 3}))
