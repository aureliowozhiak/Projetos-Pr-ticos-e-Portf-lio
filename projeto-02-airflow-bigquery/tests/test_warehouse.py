from pathlib import Path

from src.ingest import _sample_frame
from src.transform import build_country_daily, build_country_summary, melt_confirmed
from src.warehouse import DuckDBWarehouse


def test_duckdb_roundtrip(tmp_path: Path):
    db = tmp_path / "test.duckdb"
    wh = DuckDBWarehouse(db)
    tidy = melt_confirmed(_sample_frame())
    daily = build_country_daily(tidy)
    summary = build_country_summary(daily)

    assert wh.write_table(tidy, "covid_confirmed_tidy") == len(tidy)
    assert wh.write_table(daily, "covid_country_daily") == len(daily)
    assert wh.write_table(summary, "covid_country_summary") == len(summary)

    top = wh.query(
        "SELECT country FROM analytics.covid_country_summary ORDER BY max_confirmed DESC LIMIT 1"
    )
    assert not top.empty
    wh.close()