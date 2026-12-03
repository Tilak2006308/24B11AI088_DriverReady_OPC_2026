"""Database layer: connection helper, schema and sample data (SQLite)."""
import os
import random
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventory.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL UNIQUE,
    category   TEXT    NOT NULL,
    quantity   INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    price      REAL    NOT NULL DEFAULT 0 CHECK (price >= 0),
    supplier   TEXT    NOT NULL DEFAULT '',
    min_stock  INTEGER NOT NULL DEFAULT 10 CHECK (min_stock >= 0),
    created_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transactions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    type       TEXT    NOT NULL CHECK (type IN ('IN', 'OUT')),   -- IN = stock-in, OUT = stock-out (sale)
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    date       TEXT    NOT NULL,                                  -- YYYY-MM-DD
    note       TEXT    NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_tx_product ON transactions(product_id);
CREATE INDEX IF NOT EXISTS idx_tx_date    ON transactions(date);
"""

# name, category, quantity, price (INR), supplier, min_stock, typical monthly sales
SAMPLE_PRODUCTS = [
    ("Laptop", "Electronics", 50, 59999, "TechSource India", 10, 18),
    ("Smartphone", "Electronics", 0, 25999, "TechSource India", 15, 30),
    ("Wireless Headphones", "Electronics", 5, 2499, "SoundWave Ltd", 20, 35),
    ("Gaming Mouse", "Electronics", 8, 1299, "SoundWave Ltd", 15, 28),
    ("Mechanical Keyboard", "Electronics", 42, 3499, "SoundWave Ltd", 12, 15),
    ("Smart Watch", "Electronics", 26, 7999, "TechSource India", 10, 14),
    ("Bluetooth Speaker", "Electronics", 60, 2999, "SoundWave Ltd", 15, 20),
    ("T-Shirt", "Clothing", 120, 799, "FashionHub", 30, 45),
    ("Jeans", "Clothing", 75, 1799, "FashionHub", 20, 25),
    ("Hoodie", "Clothing", 18, 1499, "FashionHub", 20, 22),
    ("Sneakers", "Footwear", 30, 2499, "StepUp Traders", 35, 24),
    ("Running Shoes", "Footwear", 55, 3299, "StepUp Traders", 15, 16),
    ("Sandals", "Footwear", 90, 599, "StepUp Traders", 20, 12),
    ("Water Bottle", "Home & Kitchen", 10, 499, "HomeEssentials", 20, 38),
    ("Coffee Mug", "Home & Kitchen", 140, 299, "HomeEssentials", 25, 10),
    ("Desk Lamp", "Home & Kitchen", 35, 899, "HomeEssentials", 10, 9),
    ("Notebook", "Stationery", 300, 99, "PaperWorld", 50, 60),
    ("Ball Pen Pack", "Stationery", 200, 149, "PaperWorld", 40, 45),
    ("Backpack", "Accessories", 48, 1599, "FashionHub", 15, 17),
    ("Office Chair", "Furniture", 0, 6999, "FurniCo", 5, 8),
]


@contextmanager
def db():
    """Open a connection, commit on success, roll back on error, always close."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def complete_months(n=12):
    """The last n COMPLETE months (excluding the current one) as 'YYYY-MM', oldest first."""
    d = date.today().replace(day=1)
    months = []
    for _ in range(n):
        d = (d - timedelta(days=1)).replace(day=1)
        months.append(d.strftime("%Y-%m"))
    return months[::-1]


def upcoming_months(n=3):
    """Starting with the first month after the last complete month."""
    d = date.today().replace(day=1)
    months = []
    for _ in range(n):
        months.append(d.strftime("%Y-%m"))
        d = (d + timedelta(days=32)).replace(day=1)
    return months


def _seed(conn):
    """Insert sample products and 12 months of generated sales history."""
    rnd = random.Random(42)
    months = complete_months(12)
    season = {1: .9, 2: .85, 3: .95, 4: 1, 5: 1, 6: .95, 7: .95, 8: 1, 9: 1.05, 10: 1.25, 11: 1.35, 12: 1.2}

    for name, cat, qty, price, supplier, min_stock, base in SAMPLE_PRODUCTS:
        cur = conn.execute(
            "INSERT INTO products (name, category, quantity, price, supplier, min_stock) VALUES (?,?,?,?,?,?)",
            (name, cat, qty, price, supplier, min_stock),
        )
        pid = cur.lastrowid
        slope = rnd.uniform(-0.01, 0.045)  # gentle growth or decline per product
        for i, ym in enumerate(months):
            year, month = map(int, ym.split("-"))
            total = max(1, round(base * (1 + slope * i) * season[month] * rnd.uniform(0.85, 1.15)))
            parts = rnd.randint(2, 4)
            for _ in range(parts):
                q = max(1, total // parts)
                conn.execute(
                    "INSERT INTO transactions (product_id, type, quantity, date, note) VALUES (?,?,?,?,?)",
                    (pid, "OUT", q, f"{ym}-{rnd.randint(1, 28):02d}", "Customer sale"),
                )
            if i % 3 == 0:  # a restock every quarter
                conn.execute(
                    "INSERT INTO transactions (product_id, type, quantity, date, note) VALUES (?,?,?,?,?)",
                    (pid, "IN", base * 2, f"{ym}-{rnd.randint(1, 5):02d}", "Supplier delivery"),
                )

    # A few very recent transactions so the dashboard "Recent Transactions" is lively
    today = date.today()
    recent = [(1, "OUT", 2, "Customer sale"), (8, "IN", 60, "Supplier delivery"), (3, "OUT", 4, "Customer sale"),
              (14, "OUT", 5, "Customer sale"), (17, "IN", 100, "Supplier delivery")]
    for pid, t, q, note in recent:
        d = today - timedelta(days=rnd.randint(0, 2))
        conn.execute("INSERT INTO transactions (product_id, type, quantity, date, note) VALUES (?,?,?,?,?)",
                     (pid, t, q, d.isoformat(), note))


def init_db(reset=False):
    """Create tables and (if the database is empty) load sample data."""
    if reset and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    with db() as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            _seed(conn)


if __name__ == "__main__":
    init_db(reset=True)
    print("Database reset and sample data loaded ->", DB_PATH)
