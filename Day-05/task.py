"""Day 05: practice parameterized SQL and transactional stock updates."""
import sqlite3
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        connection = sqlite3.connect(Path(temp_dir) / "inventory.sqlite")
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("""CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            quantity INTEGER NOT NULL CHECK(quantity >= 0),
            reorder_level INTEGER NOT NULL CHECK(reorder_level >= 0)
        )""")
        connection.execute("INSERT INTO products(name, quantity, reorder_level) VALUES (?, ?, ?)",
                           ("Rice", 18, 20))
        connection.commit()

        try:
            with connection:
                cursor = connection.execute(
                    "UPDATE products SET quantity = quantity - ? WHERE name = ? AND quantity >= ?",
                    (25, "Rice", 25),
                )
                if cursor.rowcount == 0:
                    raise ValueError("Not enough stock; transaction rolled back.")
        except ValueError as error:
            print(error)

        row = connection.execute("SELECT name, quantity FROM products WHERE name = ?", ("Rice",)).fetchone()
        print(f"Stored record: {row[0]} has {row[1]} units")
        connection.close()


if __name__ == "__main__":
    main()
