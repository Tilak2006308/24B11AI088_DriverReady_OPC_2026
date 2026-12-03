"""Demand prediction with a simple Linear Regression model (scikit-learn + pandas + numpy).

How it works (beginner-friendly):
  1. Sum each product's stock-out (sales) quantities per month for the last 12 complete months.
  2. Fit a straight line through those 12 points: month number -> units sold.
  3. Extend the line 3 months into the future. That is the predicted demand.
  4. Reorder quantity = predicted demand + safety stock (minimum stock) - current stock.
"""
import math
from datetime import datetime

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from database import complete_months, upcoming_months


def label(ym):
    """'2026-11' -> 'Nov 2026'"""
    return datetime.strptime(ym + "-01", "%Y-%m-%d").strftime("%b %Y")


def sales_table(conn, n_months=12):
    """Return (months, DataFrame) where rows = product_id and columns = month with units sold."""
    months = complete_months(n_months)
    df = pd.read_sql_query(
        "SELECT product_id, substr(date, 1, 7) AS month, quantity FROM transactions WHERE type = 'OUT'", conn
    )
    if df.empty:
        return months, pd.DataFrame(columns=months)
    table = df.pivot_table(index="product_id", columns="month", values="quantity", aggfunc="sum", fill_value=0)
    return months, table.reindex(columns=months, fill_value=0)


def fit_and_forecast(series, steps=3):
    """Fit a line to the series; return (fitted values, future predictions), never below zero."""
    y = np.array(series, dtype=float)
    x = np.arange(len(y)).reshape(-1, 1)
    model = LinearRegression().fit(x, y)
    fitted = model.predict(x)
    future = model.predict(np.arange(len(y), len(y) + steps).reshape(-1, 1))
    return np.clip(fitted, 0, None), np.clip(future, 0, None)


def get_predictions(conn, steps=3):
    months, table = sales_table(conn)
    future_months = upcoming_months(steps)
    products = conn.execute("SELECT * FROM products ORDER BY name").fetchall()

    items = []
    total_hist = np.zeros(len(months))
    for p in products:
        history = table.loc[p["id"]].tolist() if p["id"] in table.index else [0] * len(months)
        total_hist += np.array(history)
        _, future = fit_and_forecast(history, steps)
        next_month = int(round(future[0]))
        needs_reorder = p["quantity"] <= p["min_stock"] or p["quantity"] < next_month
        reorder_qty = max(0, math.ceil(next_month + p["min_stock"] - p["quantity"])) if needs_reorder else 0
        if p["quantity"] == 0:
            action, priority = "Reorder urgently", 0
        elif needs_reorder:
            action, priority = "Reorder soon", 1
        else:
            action, priority = "Stock is sufficient", 2
        items.append({
            "id": p["id"], "name": p["name"], "category": p["category"], "quantity": p["quantity"],
            "min_stock": p["min_stock"], "history": [int(v) for v in history],
            "forecast": [int(round(v)) for v in future], "next_month": next_month,
            "reorder_qty": reorder_qty, "action": action, "priority": priority,
        })
    items.sort(key=lambda i: (i["priority"], -i["reorder_qty"]))

    fitted, future_total = fit_and_forecast(total_hist, steps)
    return {
        "months": [label(m) for m in months],
        "future_months": [label(m) for m in future_months],
        "total_history": [int(v) for v in total_hist],
        "total_fitted": [int(round(v)) for v in fitted],
        "total_forecast": [int(round(v)) for v in future_total],
        "products": items,
    }


def sales_summary(conn):
    """Top-selling (last 12 months) and slow-moving (last 3 months) products."""
    months, table = sales_table(conn)
    products = conn.execute("SELECT * FROM products").fetchall()
    rows = []
    for p in products:
        hist = table.loc[p["id"]].tolist() if p["id"] in table.index else [0] * len(months)
        rows.append({"name": p["name"], "category": p["category"], "quantity": p["quantity"],
                     "units_12m": int(sum(hist)), "units_3m": int(sum(hist[-3:]))})
    top = sorted(rows, key=lambda r: -r["units_12m"])[:5]
    slow = sorted([r for r in rows if r["quantity"] > 0], key=lambda r: r["units_3m"])[:5]
    return {"top_selling": top, "slow_moving": slow}
