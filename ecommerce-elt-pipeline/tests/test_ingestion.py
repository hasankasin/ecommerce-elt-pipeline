"""Unit tests for ingestion logic."""
import json
from pathlib import Path

import pandas as pd
import pytest


DATA_DIR = Path(__file__).parent.parent / "data"


def test_orders_csv_loads_and_has_required_cols():
    df = pd.read_csv(DATA_DIR / "orders.csv")
    required = {"order_id", "customer_id", "created_at", "total_amount", "status"}
    assert required.issubset(df.columns)
    assert len(df) > 0


def test_customers_csv_loads_and_has_required_cols():
    df = pd.read_csv(DATA_DIR / "customers.csv")
    required = {"customer_id", "name", "email", "country", "signup_date"}
    assert required.issubset(df.columns)
    assert df["customer_id"].is_unique


def test_products_json_loads():
    with open(DATA_DIR / "products.json") as f:
        products = json.load(f)
    assert len(products) > 0
    assert all("id" in p and "category" in p and "price" in p for p in products)


def test_orders_amounts_are_positive():
    df = pd.read_csv(DATA_DIR / "orders.csv")
    assert (df["total_amount"] >= 0).all()


def test_order_statuses_are_valid():
    df = pd.read_csv(DATA_DIR / "orders.csv")
    valid = {"pending", "shipped", "delivered", "cancelled", "returned"}
    assert set(df["status"].str.lower().unique()).issubset(valid)
