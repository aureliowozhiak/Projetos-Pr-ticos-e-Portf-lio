from __future__ import annotations

import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import settings
from app.db.session import wait_for_db
from app.ingest.clean import clean_countries
from app.ingest.fetch import fetch_countries
from app.ingest.load import load_countries
from app.logging_setup import setup_logging

logger = logging.getLogger(__name__)


def run() -> dict:
    setup_logging(settings.log_level)
    engine = wait_for_db()
    raw = fetch_countries(settings.ingest_region)
    cleaned = clean_countries(raw)
    loaded = load_countries(engine, cleaned)
    summary = {"raw": len(raw), "cleaned": len(cleaned), "loaded": loaded}
    logger.info("ingest_summary %s", summary)
    print(summary)
    return summary


if __name__ == "__main__":
    run()