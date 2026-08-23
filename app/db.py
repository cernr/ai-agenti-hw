from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "warehouse.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                unit_price REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS stock_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                quantity_change INTEGER NOT NULL,
                reason TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.execute(
            """
            INSERT OR IGNORE INTO products (sku, name, category, unit_price, stock)
            VALUES
                ('SKU-1001', 'Laptop Pro 14', 'Elektronika', 24990.0, 12),
                ('SKU-1002', 'Mechanická klávesnice', 'Periferie', 1890.0, 28),
                ('SKU-1003', 'Myš bezdrátová', 'Periferie', 690.0, 41),
                ('SKU-1004', 'Monitor 27', 'Elektronika', 5490.0, 9),
                ('SKU-1005', 'USB-C kabel', 'Příslušenství', 290.0, 64)
            """
        )
        conn.commit()
    finally:
        conn.close()


def list_products() -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT sku, name, category, unit_price, stock FROM products ORDER BY name"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def find_products_by_name(search: str | None) -> list[dict]:
    conn = get_connection()
    try:
        if not search or not search.strip():
            return list_products()

        like_query = f"%{search.strip()}%"
        rows = conn.execute(
            """
            SELECT sku, name, category, unit_price, stock
            FROM products
            WHERE LOWER(name) LIKE LOWER(?) OR LOWER(sku) LIKE LOWER(?)
            ORDER BY name
            """,
            (like_query, like_query),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_product_details(product_name: str) -> dict | None:
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT sku, name, category, unit_price, stock
            FROM products
            WHERE LOWER(name) = LOWER(?)
            LIMIT 1
            """,
            (product_name.strip(),),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def query_stock_db(product_name: str | None = None) -> list[dict]:
    if product_name:
        product = get_product_details(product_name)
        return [product] if product else []
    return list_products()


def update_stock_db(product_name: str, quantity_change: int, reason: str = "manual_change") -> dict:
    if not product_name or not product_name.strip():
        raise ValueError("Název produktu nesmí být prázdný.")

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, name, stock FROM products WHERE LOWER(name) = LOWER(?) LIMIT 1",
            (product_name.strip(),),
        ).fetchone()

        if row is None:
            raise ValueError(f"Produkt '{product_name}' nebyl nalezen.")

        new_stock = int(row["stock"]) + int(quantity_change)
        if new_stock < 0:
            raise ValueError(
                f"Výsledné množství pro produkt '{row['name']}' by bylo záporné. "
                "Nelze upravit sklad na méně než 0 ks."
            )

        conn.execute(
            "UPDATE products SET stock = ? WHERE id = ?",
            (new_stock, row["id"]),
        )
        conn.execute(
            "INSERT INTO stock_log (product_name, quantity_change, reason) VALUES (?, ?, ?)",
            (row["name"], int(quantity_change), reason),
        )
        conn.commit()
        return {
            "product": row["name"],
            "old_stock": int(row["stock"]),
            "quantity_change": int(quantity_change),
            "new_stock": new_stock,
        }
    finally:
        conn.close()
