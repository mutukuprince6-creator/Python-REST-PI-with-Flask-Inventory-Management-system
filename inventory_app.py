from flask import Flask, jsonify, request, abort

from typing import List, Dict, Any
from of_fetcher import fetch_product_by_barcode_or_name
import os
from db import get_all as db_get_all, get_item as db_get_item, create_item as db_create_item, update_item as db_update_item, delete_item as db_delete_item

app = Flask(__name__)

# In-memory mock database (used when USE_DB not set)
inventory: List[Dict[str, Any]] = []
next_id = 1

USE_DB = os.environ.get("USE_DB")
DB_PATH = os.environ.get("DB_PATH", "inventory.db")


def find_item(item_id: int):
    for item in inventory:
        if item.get("id") == item_id:
            return item
    return None


@app.route("/inventory", methods=["GET"])
def get_all():
    if USE_DB:
        return jsonify(db_get_all(DB_PATH))
    return jsonify(inventory)


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_item(item_id):
    if USE_DB:
        item = db_get_item(DB_PATH, item_id)
        if not item:
            abort(404)
        return jsonify(item)
    item = find_item(item_id)
    if not item:
        abort(404)
    return jsonify(item)


@app.route("/inventory", methods=["POST"])
def create_item():
    global next_id
    data = request.get_json() or {}
    name = data.get("name")
    barcode = data.get("barcode")
    price = data.get("price", 0.0)
    stock = data.get("stock", 0)

    if not name and not barcode:
        return jsonify({"error": "Provide at least name or barcode"}), 400

    item = {
        "id": next_id,
        "name": name,
        "barcode": barcode,
        "price": price,
        "stock": stock,
        "details": None,
    }

    # Try to fetch details from OpenFoodFacts
    try:
        details = fetch_product_by_barcode_or_name(barcode or name)
        if details and details.get("status") == 1:
            item["details"] = details.get("product")
    except Exception:
        pass

    # Try to persist to DB if requested
    if USE_DB:
        try:
            created = db_create_item(DB_PATH, item)
            return jsonify(created), 201
        except Exception:
            pass

    inventory.append(item)
    next_id += 1
    return jsonify(item), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_item(item_id):
    data = request.get_json() or {}
    if USE_DB:
        # If refresh requested, fetch details then update
        if data.get("refresh_details"):
            try:
                details = fetch_product_by_barcode_or_name(data.get("barcode") or data.get("name") or db_get_item(DB_PATH, item_id).get("barcode"))
                if details and details.get("status") == 1:
                    data["details"] = details.get("product")
            except Exception:
                pass
        updated = db_update_item(DB_PATH, item_id, data)
        if not updated:
            abort(404)
        return jsonify(updated)

    item = find_item(item_id)
    if not item:
        abort(404)
    # Allow updating price and stock and name
    for key in ("price", "stock", "name", "barcode"):
        if key in data:
            item[key] = data[key]

    # Optionally refresh details
    if data.get("refresh_details"):
        try:
            details = fetch_product_by_barcode_or_name(item.get("barcode") or item.get("name"))
            if details and details.get("status") == 1:
                item["details"] = details.get("product")
        except Exception:
            pass

    return jsonify(item)


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    if USE_DB:
        ok = db_delete_item(DB_PATH, item_id)
        if not ok:
            abort(404)
        return jsonify({"deleted": item_id})

    item = find_item(item_id)
    if not item:
        abort(404)
    inventory.remove(item)
    return jsonify({"deleted": item_id})


if __name__ == "__main__":
    app.run(debug=True)
