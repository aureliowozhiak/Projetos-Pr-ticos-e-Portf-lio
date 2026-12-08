import pandas as pd

from src.ingest import _sample_frame
from src.transform import build_country_daily, build_country_summary, melt_confirmed


def test_melt_and_daily_metrics():
    raw = _sample_frame()
    tidy = melt_confirmed(raw)
    assert set(tidy.columns) == {"country", "province", "lat", "lon", "report_date", "confirmed"}
    assert tidy["confirmed"].min() >= 0

    daily = build_country_daily(tidy)
    assert "new_cases" in daily.columns
    assert (daily["new_cases"] >= 0).all()

    summary = build_country_summary(daily)
    assert "Brazil" in set(summary["country"])
    assert summary["max_confirmed"].max() > 0


def test_melt_rejects_bad_schema():
    bad = pd.DataFrame({"foo": [1]})
    try:
        melt_confirmed(bad)
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "missing id columns" in str(exc)