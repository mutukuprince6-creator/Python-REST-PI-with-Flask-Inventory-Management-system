import sys
import os
import pytest
from unittest.mock import patch

# Ensure project root is on sys.path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import of_fetcher


@patch('of_fetcher.requests.get')
def test_fetch_by_barcode(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"status": 1, "product": {"product_name": "Mock"}}
    res = of_fetcher.fetch_product_by_barcode_or_name('123456789')
    assert res['status'] == 1


@patch('of_fetcher.requests.get')
def test_fetch_by_name(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"products": [{"product_name": "Search Mock"}]}
    res = of_fetcher.fetch_product_by_barcode_or_name('Almond')
    assert res['status'] == 1


@patch('of_fetcher.requests.get')
def test_of_fetcher_timeout(mock_get):
    from requests.exceptions import Timeout
    mock_get.side_effect = Timeout()
    res = of_fetcher.fetch_product_by_barcode_or_name('000')
    assert res is None
