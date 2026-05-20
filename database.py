import sqlite3
from datetime import datetime

DB_NAME = "deals.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_state (
            product_id TEXT PRIMARY KEY,
            available INTEGER,
            last_price REAL,
            last_checked TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts_sent (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            name TEXT,
            store TEXT,
            price REAL,
            url TEXT,
            sent_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            price REAL,
            checked_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def get_product_state(product_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT available, last_price
        FROM product_state
        WHERE product_id = ?
    """, (product_id,))

    result = cursor.fetchone()
    conn.close()

    if result is None:
        return None

    return {
        "available": bool(result[0]),
        "last_price": result[1]
    }


def save_product_state(product_id, available, price):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO product_state (
            product_id, available, last_price, last_checked
        )
        VALUES (?, ?, ?, ?)
    """, (
        product_id,
        int(available),
        price,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


def save_alert(product):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO alerts_sent (
            product_id, name, store, price, url, sent_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        product["id"],
        product["name"],
        product["store"],
        product.get("price"),
        product["url"],
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()

def save_price_history(product_id, price):
    if price is None:
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO price_history (product_id, price, checked_at)
        VALUES (?, ?, ?)
    """, (
        product_id,
        price,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


def get_average_price(product_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT AVG(price)
        FROM price_history
        WHERE product_id = ?
    """, (product_id,))

    result = cursor.fetchone()[0]
    conn.close()

    return result