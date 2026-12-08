"""Ad-hoc SQL against the local DuckDB warehouse."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.warehouse import get_warehouse


DEFAULT_SQL = """
SELECT country, max_confirmed, total_new_cases
FROM analytics.covid_country_summary
ORDER BY max_confirmed DESC
LIMIT 10
"""


def main() -> None:
    sql = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SQL
    wh = get_warehouse()
    df = wh.query(sql)
    print(df.to_string(index=False))
    if hasattr(wh, "close"):
        wh.close()


if __name__ == "__main__":
    main()