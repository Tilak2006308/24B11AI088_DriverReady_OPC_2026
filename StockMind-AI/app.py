"""StockMind AI - Flask backend. Run with:  python app.py"""
import csv
import hmac
import io
import os
import secrets
import sqlite3
from datetime import date
from pathlib import Path

from flask import Flask, Response, jsonify, redirect, render_template, request, session, url_for
from dotenv import load_dotenv

import chatbot
import ml
from database import db, init_db

load_dotenv(Path(__file__).with_name(".env"))

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "").lower() == "true",
)


@app.before_request
def require_admin_login():
    if request.endpoint in {"login", "static"} or session.get("admin_authenticated"):
        return None
    if request.path.startswith("/api/"):
        return error("Please sign in to continue.", 401)
    return redirect(url_for("login"))


# ---------- helpers ----------
def status_of(quantity, min_stock):
    if quantity == 0:
        return "out_of_stock"
    return "low_stock" if quantity <= min_stock else "in_stock"


def product_dict(row):
    d = dict(row)
    d["status"] = status_of(d["quantity"], d["min_stock"])
    return d


def number(data, key, cast, label, minimum=0):
    """Read a number from JSON and validate it."""
    raw = data.get(key)
    try:
        if isinstance(raw, bool) or raw in (None, ""):
            raise ValueError
        value = cast(raw)
        if cast is int and float(raw) != value:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a valid {'whole ' if cast is int else ''}number.")
    if value < minimum:
        raise ValueError(f"{label} cannot be less than {minimum}.")
    return value


def clean_product(data):
    name = str(data.get("name") or "").strip()
    category = str(data.get("category") or "").strip()
    if not name:
        raise ValueError("Product name is required.")
    if not category:
        raise ValueError("Category is required.")
    if len(name) > 80:
        raise ValueError("Product name is too long (max 80 characters).")
    return {
        "name": name,
        "category": category,
        "quantity": number(data, "quantity", int, "Quantity"),
        "price": number(data, "price", float, "Price"),
        "supplier": str(data.get("supplier") or "").strip(),
        "min_stock": number(data, "min_stock", int, "Minimum stock"),
    }


def error(message, code=400):
    return jsonify({"error": message}), code


@app.errorhandler(404)
def not_found(_):
    if request.path.startswith("/api/"):
        return error("Not found.", 404)
    return render_template("index.html"), 200


@app.errorhandler(500)
def server_error(_):
    return error("Unexpected server error. Please try again.", 500)


# ---------- pages ----------
@app.get("/")
def index():
    return render_template("index.html", admin_username=session["admin_username"])


@app.route("/login", methods=["GET", "POST"])
def login():
    configured_username = os.getenv("ADMIN_USERNAME", "")
    configured_password = os.getenv("ADMIN_PASSWORD", "")
    message = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not configured_username or not configured_password:
            message = "Admin sign-in is not configured. Set ADMIN_USERNAME and ADMIN_PASSWORD in .env."
        elif (
            hmac.compare_digest(username.encode("utf-8"), configured_username.encode("utf-8"))
            and hmac.compare_digest(password.encode("utf-8"), configured_password.encode("utf-8"))
        ):
            session.clear()
            session["admin_authenticated"] = True
            session["admin_username"] = configured_username
            return redirect(url_for("index"))
        else:
            message = "The username or password is incorrect."
    return render_template(
        "login.html",
        error=message,
        configured=bool(configured_username and configured_password),
    )


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- products (CRUD) ----------
@app.get("/api/products")
def list_products():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()
    sql, params = "SELECT * FROM products WHERE 1=1", []
    if q:
        sql += " AND (name LIKE ? OR category LIKE ? OR supplier LIKE ?)"
        params += [f"%{q}%"] * 3
    if category:
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY id"
    with db() as conn:
        rows = [product_dict(r) for r in conn.execute(sql, params)]
        categories = [r[0] for r in conn.execute("SELECT DISTINCT category FROM products ORDER BY category")]
    if status:
        rows = [r for r in rows if r["status"] == status]
    return jsonify({"products": rows, "categories": categories})


@app.post("/api/products")
def add_product():
    try:
        p = clean_product(request.get_json(silent=True) or {})
        with db() as conn:
            cur = conn.execute(
                "INSERT INTO products (name, category, quantity, price, supplier, min_stock) VALUES (?,?,?,?,?,?)",
                (p["name"], p["category"], p["quantity"], p["price"], p["supplier"], p["min_stock"]))
            if p["quantity"] > 0:
                conn.execute("INSERT INTO transactions (product_id, type, quantity, date, note) VALUES (?,?,?,?,?)",
                             (cur.lastrowid, "IN", p["quantity"], date.today().isoformat(), "Opening stock"))
        return jsonify({"id": cur.lastrowid, "message": "Product added."}), 201
    except ValueError as e:
        return error(str(e))
    except sqlite3.IntegrityError:
        return error("A product with this name already exists.", 409)


@app.put("/api/products/<int:pid>")
def update_product(pid):
    try:
        p = clean_product(request.get_json(silent=True) or {})
        with db() as conn:
            cur = conn.execute(
                "UPDATE products SET name=?, category=?, quantity=?, price=?, supplier=?, min_stock=? WHERE id=?",
                (p["name"], p["category"], p["quantity"], p["price"], p["supplier"], p["min_stock"], pid))
            if cur.rowcount == 0:
                return error("Product not found.", 404)
        return jsonify({"message": "Product updated."})
    except ValueError as e:
        return error(str(e))
    except sqlite3.IntegrityError:
        return error("A product with this name already exists.", 409)


@app.delete("/api/products/<int:pid>")
def delete_product(pid):
    with db() as conn:
        cur = conn.execute("DELETE FROM products WHERE id = ?", (pid,))
        if cur.rowcount == 0:
            return error("Product not found.", 404)
    return jsonify({"message": "Product deleted."})


# ---------- stock-in / stock-out ----------
@app.get("/api/transactions")
def list_transactions():
    limit = min(request.args.get("limit", 100, type=int), 500)
    with db() as conn:
        rows = conn.execute(
            "SELECT t.id, t.type, t.quantity, t.date, t.note, p.name AS product_name "
            "FROM transactions t JOIN products p ON p.id = t.product_id "
            "ORDER BY t.date DESC, t.id DESC LIMIT ?", (limit,)).fetchall()
    return jsonify({"transactions": [dict(r) for r in rows]})


@app.post("/api/transactions")
def add_transaction():
    data = request.get_json(silent=True) or {}
    try:
        pid = number(data, "product_id", int, "Product", 1)
        qty = number(data, "quantity", int, "Quantity", 1)
        kind = str(data.get("type", "")).upper()
        if kind not in ("IN", "OUT"):
            raise ValueError("Transaction type must be IN or OUT.")
        with db() as conn:
            p = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
            if not p:
                return error("Product not found.", 404)
            new_qty = p["quantity"] + qty if kind == "IN" else p["quantity"] - qty
            if new_qty < 0:
                return error(f"Not enough stock. {p['name']} only has {p['quantity']} units.")
            conn.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_qty, pid))
            note = str(data.get("note") or "").strip()[:200] or ("Stock added" if kind == "IN" else "Stock sold")
            conn.execute("INSERT INTO transactions (product_id, type, quantity, date, note) VALUES (?,?,?,?,?)",
                         (pid, kind, qty, date.today().isoformat(), note))
        return jsonify({"message": f"Recorded. {p['name']} now has {new_qty} units.", "quantity": new_qty}), 201
    except ValueError as e:
        return error(str(e))


# ---------- dashboard / predictions / reports ----------
@app.get("/api/dashboard")
def dashboard():
    with db() as conn:
        products = [product_dict(r) for r in conn.execute("SELECT * FROM products ORDER BY id")]
        pred = ml.get_predictions(conn)
        recent = conn.execute(
            "SELECT t.type, t.quantity, t.date, t.note, p.name AS product_name FROM transactions t "
            "JOIN products p ON p.id = t.product_id ORDER BY t.date DESC, t.id DESC LIMIT 6").fetchall()
    by_status = {"in_stock": 0, "low_stock": 0, "out_of_stock": 0}
    by_category = {}
    for p in products:
        by_status[p["status"]] += 1
        by_category[p["category"]] = by_category.get(p["category"], 0) + p["quantity"]
    low = [p for p in products if p["status"] == "low_stock"]
    suggestions = {i["id"]: i["reorder_qty"] for i in pred["products"]}
    for p in low:
        p["reorder_qty"] = suggestions.get(p["id"], 0)
    top_demand = sorted(pred["products"], key=lambda i: -i["next_month"])[:8]
    return jsonify({
        "cards": {
            "total_products": len(products),
            "available_stock": sum(p["quantity"] for p in products),
            "low_stock": by_status["low_stock"],
            "out_of_stock": by_status["out_of_stock"],
            "inventory_value": sum(p["quantity"] * p["price"] for p in products),
        },
        "by_status": by_status,
        "stock_by_category": by_category,
        "low_stock_items": low[:6],
        "out_of_stock_items": [p for p in products if p["status"] == "out_of_stock"],
        "recent_transactions": [dict(r) for r in recent],
        "sales": {k: pred[k] for k in ("months", "future_months", "total_history", "total_fitted", "total_forecast")},
        "top_demand": [{"name": i["name"], "next_month": i["next_month"]} for i in top_demand],
        "forecast_month": pred["future_months"][0],
    })


@app.get("/api/predictions")
def predictions():
    with db() as conn:
        return jsonify(ml.get_predictions(conn))


@app.get("/api/reports")
def reports():
    with db() as conn:
        products = [product_dict(r) for r in conn.execute("SELECT * FROM products ORDER BY name")]
        pred = ml.get_predictions(conn)
        summary = ml.sales_summary(conn)
    valuation, total_value = {}, 0
    for p in products:
        value = p["quantity"] * p["price"]
        p["value"] = value
        total_value += value
        valuation[p["category"]] = valuation.get(p["category"], 0) + value
    return jsonify({
        "stock_report": products,
        "total_value": total_value,
        "valuation_by_category": valuation,
        "monthly_sales": {"months": pred["months"], "units": pred["total_history"]},
        **summary,
    })


@app.get("/api/reports/stock.csv")
def stock_csv():
    with db() as conn:
        rows = conn.execute("SELECT * FROM products ORDER BY name").fetchall()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["ID", "Name", "Category", "Quantity", "Min Stock", "Price (INR)", "Value (INR)", "Supplier", "Status"])
    for r in rows:
        w.writerow([r["id"], r["name"], r["category"], r["quantity"], r["min_stock"], r["price"],
                    r["quantity"] * r["price"], r["supplier"], status_of(r["quantity"], r["min_stock"])])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=stock_report.csv"})


# ---------- chatbot ----------
@app.post("/api/chat")
def chat():
    message = str((request.get_json(silent=True) or {}).get("message", "")).strip()
    if not message:
        return error("Please type a question.")
    with db() as conn:
        try:
            return jsonify({"reply": chatbot.reply(conn, message[:300])})
        except chatbot.AIServiceError as exc:
            return error(str(exc), 502)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
