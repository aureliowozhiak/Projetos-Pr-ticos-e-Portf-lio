from __future__ import annotations

import logging
import time

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings

logger = logging.getLogger(__name__)

_engine: Engine | None = None
SessionLocal: sessionmaker | None = None


def get_engine() -> Engine:
    global _engine, SessionLocal
    if _engine is None:
        _engine = create_engine(settings.sqlalchemy_url, pool_pre_ping=True)
        SessionLocal = sessionmaker(bind=_engine, autoflush=False, autocommit=False)
    return _engine


def get_session() -> Session:
    get_engine()
    assert SessionLocal is not None
    return SessionLocal()


def wait_for_db(retries: int = 30, delay: float = 2.0) -> Engine:
    engine = get_engine()
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("database_ready attempt=%s", attempt)
            return engine
        except Exception as exc:  # noqa: BLE001
            last = exc
            logger.warning("database_not_ready attempt=%s error=%s", attempt, exc)
            time.sleep(delay)
    raise RuntimeError("PostgreSQL unavailable") from last