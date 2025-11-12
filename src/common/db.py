"""Database setup for Parking System using SQLAlchemy.

Supports PostgreSQL (recommended for prod) via environment variables and
falls back to local SQLite (parking.db) when not configured.

Environment variables supported (any one of):
- DATABASE_URL (full SQLAlchemy URL)
- POSTGRES_URL or POSTGRESQL_URL (full URL)
- Or composed from:
    POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD
"""
from __future__ import annotations

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

# Compute project root (two levels up from this file: .../src/common/db.py -> .../)
HERE = os.path.abspath(os.path.dirname(__file__))
SRC_DIR = os.path.dirname(HERE)
PROJECT_ROOT = os.path.dirname(SRC_DIR)
DB_PATH = os.path.join(PROJECT_ROOT, "parking.db")


def _get_database_url() -> str:
    # 1) Explicit full URLs
    env_url = (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("POSTGRESQL_URL")
    )
    if env_url:
        # Normalize common Postgres URL schemes to explicit driver
        if env_url.startswith("postgres://"):
            env_url = env_url.replace("postgres://", "postgresql+psycopg2://", 1)
        elif env_url.startswith("postgresql://") and "+psycopg2://" not in env_url:
            env_url = env_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return env_url

    # 2) Compose Postgres URL from parts
    host = os.getenv("POSTGRES_HOST")
    if host:
        port = os.getenv("POSTGRES_PORT", "5432")
        name = os.getenv("POSTGRES_DB", "parking")
        user = os.getenv("POSTGRES_USER", "postgres")
        password = os.getenv("POSTGRES_PASSWORD", "admin")
        return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"

    # 3) Fallback to sqlite file
    return f"sqlite:///{DB_PATH}"


DATABASE_URL = _get_database_url()

# Create engine and session factory
_engine_kwargs = dict(echo=False, future=True, pool_pre_ping=True)
if DATABASE_URL.startswith("sqlite:///"):
    # Allow using the engine from multiple threads (Flask dev server, etc.)
    _engine_kwargs["connect_args"] = {"check_same_thread": False}
engine = create_engine(DATABASE_URL, **_engine_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


@contextmanager
def get_db():
    """Context manager-style generator for a DB session.
    Example:
        with get_db() as db:
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create DB/tables if they don't exist.

    For SQLite fallback, ensure the parent folder exists. For Postgres, assumes the
    database itself already exists and credentials are valid.
    """
    if DATABASE_URL.startswith("sqlite:///"):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    from src.common.db_models import Base  # import here to avoid circulars
    Base.metadata.create_all(bind=engine)
