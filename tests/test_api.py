import sys
import os
import pytest

# Ensure project root is on sys.path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import inventory_app
from inventory_app import app, inventory


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        # Reset inventory
        inventory.clear()
        inventory_app.next_id = 1
        yield c


def test_create_and_get_item(client):
    resp = client.post('/inventory', json={"name": "Test Milk", "price": 2.5, "stock": 10})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['id'] == 1

    resp2 = client.get('/inventory/1')
    assert resp2.status_code == 200
    data2 = resp2.get_json()
    assert data2['name'] == 'Test Milk'


def test_update_and_delete(client):
    client.post('/inventory', json={"name": "Item A", "price": 1.0, "stock": 5})
    resp = client.patch('/inventory/1', json={"price": 2.0, "stock": 8})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['price'] == 2.0
    assert data['stock'] == 8

    resp2 = client.delete('/inventory/1')
    assert resp2.status_code == 200
    assert client.get('/inventory/1').status_code == 404
