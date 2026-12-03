"""Day 04: apply explicit, validated stock movements."""


def move_stock(current, amount, movement):
    if not isinstance(amount, int) or amount <= 0:
        return {"error": "Quantity must be a positive whole number.", "quantity": current}
    if movement == "stock_in":
        return {"quantity": current + amount}
    if movement == "stock_out":
        if amount > current:
            return {"error": "Insufficient stock; no change was made.", "quantity": current}
        return {"quantity": current - amount}
    return {"error": "Movement must be stock_in or stock_out.", "quantity": current}


if __name__ == "__main__":
    stock = 18
    for movement, amount in [("stock_in", 10), ("stock_out", 4), ("stock_out", 99)]:
        result = move_stock(stock, amount, movement)
        stock = result["quantity"]
        print(movement, amount, "->", result)
    print("Final stock:", stock)
