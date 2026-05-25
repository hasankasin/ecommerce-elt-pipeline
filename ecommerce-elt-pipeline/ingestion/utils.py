"""Database connection utilities."""
import os
from sqlalchemy import create_engine


def get_engine():
    """Build a SQLAlchemy engine from environment variables."""
    user = os.getenv("POSTGRES_USER", "dbt_user")
    password = os.getenv("POSTGRES_PASSWORD", "dbt_pass")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "ecommerce")
    return create_engine(f"postgresql://{user}:{password}@{host}:{port}/{db}")


def log(message: str) -> None:
    """Simple timestamped logger."""
    from datetime import datetime
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")
