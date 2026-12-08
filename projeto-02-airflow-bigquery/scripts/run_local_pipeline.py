"""Run the warehouse pipeline without starting Airflow (fast local demo)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.pipeline import run_local


def main() -> None:
    result = run_local()
    print("Pipeline complete:", result)


if __name__ == "__main__":
    main()