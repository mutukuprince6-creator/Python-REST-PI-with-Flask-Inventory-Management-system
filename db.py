import sqlite3
import json
from typing import Optional, Dict, Any, List


def get_conn(path: str):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: str):
    conn = get_conn(path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            barcode TEXT,
            price REAL,
            stock INTEGER,
            details TEXT
        )
        """
    )
    conn.commit()
    return conn


def row_to_item(row: sqlite3.Row) -> Dict[str, Any]:
    details = None
    if row["details"]:
        try:
            details = json.loads(row["details"])
        except Exception:
            details = row["details"]
    return {
        "id": row["id"],
        "name": row["name"],
        "barcode": row["barcode"],
        "price": row["price"],
        "stock": row["stock"],
        "details": details,
    }


def get_all(path: str) -> List[Dict[str, Any]]:
    conn = init_db(path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM inventory")
    rows = cur.fetchall()
    return [row_to_item(r) for r in rows]


def get_item(path: str, item_id: int) -> Optional[Dict[str, Any]]:
    conn = init_db(path)
    cur = conn.cursor()
    cur.execute("SELECT * FROM inventory WHERE id = ?", (item_id,))
    row = cur.fetchone()
    if not row:
        return None
    return row_to_item(row)


def create_item(path: str, item: Dict[str, Any]) -> Dict[str, Any]:
    conn = init_db(path)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO inventory (name, barcode, price, stock, details) VALUES (?, ?, ?, ?, ?)",
        (item.get("name"), item.get("barcode"), item.get("price", 0.0), item.get("stock", 0), json.dumps(item.get("details")) if item.get("details") is not None else None),
    )
    conn.commit()
    item_id = cur.lastrowid
    return get_item(path, item_id)


def update_item(path: str, item_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    conn = init_db(path)
    cur = conn.cursor()
    # Fetch existing
    existing = get_item(path, item_id)
    if not existing:
        return None
    name = data.get("name", existing.get("name"))
    barcode = data.get("barcode", existing.get("barcode"))
    price = data.get("price", existing.get("price"))
    stock = data.get("stock", existing.get("stock"))
    details = data.get("details", existing.get("details"))
    cur.execute(
        "UPDATE inventory SET name = ?, barcode = ?, price = ?, stock = ?, details = ? WHERE id = ?",
        (name, barcode, price, stock, json.dumps(details) if details is not None else None, item_id),
    )
    conn.commit()
    return get_item(path, item_id)


def delete_item(path: str, item_id: int) -> bool:
    conn = init_db(path)
    cur = conn.cursor()
    cur.execute("DELETE FROM inventory WHERE id = ?", (item_id,))
    conn.commit()
    return cur.rowcount > 0
