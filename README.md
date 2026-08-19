# Flask Inventory Management (CLI + API)

Simple inventory management system using Flask and a CLI frontend. Uses OpenFoodFacts to enrich product details.

Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Run the API

```bash
python inventory_app.py
```

Use the CLI (in another terminal)

```bash
python cli.py list
python cli.py add --name "Almond Milk" --price 3.5 --stock 10
```

Run tests

```bash
pytest -q
```

API Endpoints

- `GET /inventory` - list all
- `GET /inventory/<id>` - get item
- `POST /inventory` - create item (json: name, barcode, price, stock)
- `PATCH /inventory/<id>` - update fields
- `DELETE /inventory/<id>` - delete item
