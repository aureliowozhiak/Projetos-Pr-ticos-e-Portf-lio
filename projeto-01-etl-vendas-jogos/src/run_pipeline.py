"""End-to-end ETL entrypoint: extract → validate → transform → load."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import settings
from src.db.connection import wait_for_db
from src.etl.extract import extract_raw
from src.etl.load import load_to_postgres
from src.etl.transform import transform
from src.etl.validate import validate_raw
from src.logging_setup import setup_logging

logger = logging.getLogger(__name__)


def run(skip_load: bool = False) -> dict:
    setup_logging(settings.log_level, PROJECT_ROOT / "logs")
    settings.raw_dir.mkdir(parents=True, exist_ok=True)
    settings.processed_dir.mkdir(parents=True, exist_ok=True)

    raw = extract_raw()
    report = validate_raw(raw)

    clean = transform(raw)
    out_path = settings.processed_dir / "vgsales_clean.parquet"
    try:
        clean.to_parquet(out_path, index=False)
    except Exception:
        csv_fallback = settings.processed_dir / "vgsales_clean.csv"
        clean.to_csv(csv_fallback, index=False)
        out_path = csv_fallback
        logger.warning("parquet_unavailable wrote_csv=%s", csv_fallback)

    loaded = 0
    if not skip_load:
        engine = wait_for_db()
        loaded = load_to_postgres(clean, engine=engine)

    summary = {
        "raw_rows": report.row_count,
        "duplicates_found": report.duplicate_rows,
        "clean_rows": len(clean),
        "loaded_fact_rows": loaded,
        "processed_path": str(out_path),
    }
    logger.info("pipeline_complete summary=%s", summary)
    print(summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run video game sales ETL")
    parser.add_argument("--skip-load", action="store_true", help="Transform only (no Postgres)")
    args = parser.parse_args(argv)
    try:
        run(skip_load=args.skip_load)
    except Exception as exc:  # noqa: BLE001
        setup_logging()
        logging.getLogger(__name__).exception("pipeline_failed error=%s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
