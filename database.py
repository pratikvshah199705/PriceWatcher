import sqlite3
from datetime import datetime

DB = "pricewatcher.db"


def _conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init():
    with _conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id           INTEGER PRIMARY KEY,
                name         TEXT NOT NULL,
                url          TEXT NOT NULL,
                selector     TEXT NOT NULL,
                target_price REAL NOT NULL,
                current_price REAL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id         INTEGER PRIMARY KEY,
                product_id INTEGER,
                price      REAL,
                checked_at TEXT
            )
        """)


def add(name, url, selector, target_price):
    with _conn() as conn:
        cur = conn.execute(
            "INSERT INTO products (name, url, selector, target_price) VALUES (?, ?, ?, ?)",
            (name, url, selector, target_price),
        )
        return cur.lastrowid


def remove(pid):
    with _conn() as conn:
        conn.execute("DELETE FROM products WHERE id = ?", (pid,))
        conn.execute("DELETE FROM price_history WHERE product_id = ?", (pid,))


def get_all():
    with _conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM products")]


def record_price(product_id, price):
    with _conn() as conn:
        conn.execute(
            "UPDATE products SET current_price = ? WHERE id = ?",
            (price, product_id),
        )
        conn.execute(
            "INSERT INTO price_history (product_id, price, checked_at) VALUES (?, ?, ?)",
            (product_id, price, datetime.now().isoformat()),
        )


def get_history(product_id):
    with _conn() as conn:
        return [
            dict(r)
            for r in conn.execute(
                "SELECT price, checked_at FROM price_history "
                "WHERE product_id = ? ORDER BY checked_at DESC LIMIT 50",
                (product_id,),
            )
        ]
