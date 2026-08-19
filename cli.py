import click
import requests
import json

API_BASE = "http://127.0.0.1:5000"


def pretty(obj):
    click.echo(json.dumps(obj, indent=2, ensure_ascii=False))


@click.group()
def cli():
    pass


@cli.command()
def list():
    """List all inventory items"""
    resp = requests.get(f"{API_BASE}/inventory")
    resp.raise_for_status()
    pretty(resp.json())


@cli.command()
@click.option("--name", help="Product name")
@click.option("--barcode", help="Product barcode")
@click.option("--price", type=float, default=0.0)
@click.option("--stock", type=int, default=0)
def add(name, barcode, price, stock):
    """Add a new item"""
    payload = {"name": name, "barcode": barcode, "price": price, "stock": stock}
    resp = requests.post(f"{API_BASE}/inventory", json=payload)
    resp.raise_for_status()
    pretty(resp.json())


@cli.command()
@click.argument("item_id", type=int)
def get(item_id):
    resp = requests.get(f"{API_BASE}/inventory/{item_id}")
    if resp.status_code == 404:
        click.echo("Not found")
        return
    resp.raise_for_status()
    pretty(resp.json())


@cli.command()
@click.argument("item_id", type=int)
@click.option("--price", type=float)
@click.option("--stock", type=int)
@click.option("--refresh-details", is_flag=True)
def update(item_id, price, stock, refresh_details):
    payload = {}
    if price is not None:
        payload["price"] = price
    if stock is not None:
        payload["stock"] = stock
    if refresh_details:
        payload["refresh_details"] = True
    resp = requests.patch(f"{API_BASE}/inventory/{item_id}", json=payload)
    if resp.status_code == 404:
        click.echo("Not found")
        return
    resp.raise_for_status()
    pretty(resp.json())


@cli.command()
@click.argument("item_id", type=int)
def delete(item_id):
    resp = requests.delete(f"{API_BASE}/inventory/{item_id}")
    if resp.status_code == 404:
        click.echo("Not found")
        return
    resp.raise_for_status()
    pretty(resp.json())


if __name__ == "__main__":
    cli()
