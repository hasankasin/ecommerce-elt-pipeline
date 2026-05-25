"""
E-commerce data ingestion script.

Reads source CSV/JSON files from /data and loads them into the raw schema
of the Postgres warehouse. Idempotent: re-runs replace existing tables.
"""
import json
import sys
from pathlib import Path

import pandas as pd

from utils import get_engine, log

DATA_DIR = Path("/data")


def load_orders(engine) -> int:
    """Load orders.csv → raw.orders"""
    df = pd.read_csv(DATA_DIR / "orders.csv", parse_dates=["created_at"])
    # Basic validation
    required_cols = {"order_id", "customer_id", "created_at", "total_amount", "status"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"orders.csv missing columns: {missing}")
    df.to_sql("orders", engine, schema="raw", if_exists="replace", index=False)
    return len(df)


def load_products(engine) -> int:
    """Load products.json → raw.products (flattens nested category)"""
    with open(DATA_DIR / "products.json") as f:
        products = json.load(f)
    rows = []
    for p in products:
        rows.append({
            "product_id": p["id"],
            "name": p["name"],
            "category": p["category"]["name"],
            "category_id": p["category"]["id"],
            "price": p["price"],
            "in_stock": p["in_stock"],
        })
    df = pd.DataFrame(rows)
    df.to_sql("products", engine, schema="raw", if_exists="replace", index=False)
    return len(df)


def load_customers(engine) -> int:
    """Load customers.csv → raw.customers"""
    df = pd.read_csv(DATA_DIR / "customers.csv", parse_dates=["signup_date"])
    df.to_sql("customers", engine, schema="raw", if_exists="replace", index=False)
    return len(df)


def load_web_events(engine) -> int:
    """Load web_events.json → raw.web_events (NDJSON format)"""
    rows = []
    with open(DATA_DIR / "web_events.json") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    df = pd.DataFrame(rows)
    df["event_time"] = pd.to_datetime(df["event_time"])
    df.to_sql("web_events", engine, schema="raw", if_exists="replace", index=False)
    return len(df)


def main():
    engine = get_engine()
    
    tasks = [
        ("orders.csv → raw.orders", load_orders),
        ("products.json → raw.products", load_products),
        ("customers.csv → raw.customers", load_customers),
        ("web_events.json → raw.web_events", load_web_events),
    ]
    
    total_rows = 0
    for description, fn in tasks:
        log(f"Loading {description}")
        try:
            n = fn(engine)
            log(f"Loaded {n} rows")
            total_rows += n
        except Exception as e:
            log(f"ERROR loading {description}: {e}")
            sys.exit(1)
    
    log(f"Ingestion complete. Total rows: {total_rows}")


if __name__ == "__main__":
    main()
