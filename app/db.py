"""Database configuration shared by Alembic and the application."""
from __future__ import annotations

import os
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


def database_url() -> str:
    return os.getenv("DATABASE_URL", "sqlite:///./medical_center.db")


def make_engine(url: str | None = None) -> Engine:
    url = url or database_url()
    kwargs = {"pool_pre_ping": True}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(url, **kwargs)


engine = make_engine()
