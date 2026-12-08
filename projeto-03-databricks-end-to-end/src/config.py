from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    landing_path: Path
    delta_root: Path
    log_level: str

    @property
    def bronze_path(self) -> Path:
        return self.delta_root / "bronze" / "orders"

    @property
    def silver_path(self) -> Path:
        return self.delta_root / "silver" / "orders"

    @property
    def gold_daily_path(self) -> Path:
        return self.delta_root / "gold" / "daily_sales"

    @property
    def gold_customer_path(self) -> Path:
        return self.delta_root / "gold" / "customer_metrics"


def get_settings() -> Settings:
    landing = Path(os.getenv("LANDING_PATH", "./data/landing"))
    delta = Path(os.getenv("DELTA_ROOT", "./data/delta"))
    if not landing.is_absolute():
        landing = PROJECT_ROOT / landing
    if not delta.is_absolute():
        delta = PROJECT_ROOT / delta
    return Settings(
        landing_path=landing,
        delta_root=delta,
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )