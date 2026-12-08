"""Database engine helpers."""

from __future__ import annotations

import logging
import time

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.config import settings

logger = logging.getLogger(__name__)


def get_engine() -> Engine:
    return create_engine(settings.sqlalchemy_url, pool_pre_ping=True)


def wait_for_db(retries: int = 30, delay_seconds: float = 2.0) -> Engine:
    engine = get_engine()
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("database_ready attempt=%s", attempt)
            return engine
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.warning("database_not_ready attempt=%s error=%s", attempt, exc)
            time.sleep(delay_seconds)
    raise RuntimeError(f"PostgreSQL not reachable after {retries} attempts") from last_error
