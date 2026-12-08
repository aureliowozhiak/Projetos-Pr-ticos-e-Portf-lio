"""Transform wide JHU COVID time series into tidy analytical tables."""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)

ID_COLS = ["Province/State", "Country/Region", "Lat", "Long"]


def melt_confirmed(raw: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in ID_COLS if c not in raw.columns]
    if missing:
        raise ValueError(f"Raw frame missing id columns: {missing}")

    date_cols = [c for c in raw.columns if c not in ID_COLS]
    if not date_cols:
        raise ValueError("No date columns found in raw COVID dataset")

    tidy = raw.melt(id_vars=ID_COLS, value_vars=date_cols, var_name="report_date", value_name="confirmed")
    tidy["report_date"] = pd.to_datetime(tidy["report_date"], format="%m/%d/%y", errors="coerce")
    tidy["confirmed"] = pd.to_numeric(tidy["confirmed"], errors="coerce").fillna(0).astype("int64")
    tidy["country"] = tidy["Country/Region"].astype(str).str.strip()
    tidy["province"] = tidy["Province/State"].fillna("").astype(str).str.strip()
    tidy["lat"] = pd.to_numeric(tidy["Lat"], errors="coerce")
    tidy["lon"] = pd.to_numeric(tidy["Long"], errors="coerce")
    tidy = tidy.dropna(subset=["report_date", "country"])
    tidy = tidy[tidy["country"] != ""]
    tidy = tidy[["country", "province", "lat", "lon", "report_date", "confirmed"]]
    logger.info("transform_melt rows=%s countries=%s", len(tidy), tidy["country"].nunique())
    return tidy.reset_index(drop=True)


def build_country_daily(tidy: pd.DataFrame) -> pd.DataFrame:
    daily = (
        tidy.groupby(["country", "report_date"], as_index=False)["confirmed"]
        .sum()
        .sort_values(["country", "report_date"])
    )
    daily["new_cases"] = daily.groupby("country")["confirmed"].diff().fillna(daily["confirmed"]).clip(lower=0).astype("int64")
    logger.info("transform_country_daily rows=%s", len(daily))
    return daily.reset_index(drop=True)


def build_country_summary(daily: pd.DataFrame) -> pd.DataFrame:
    summary = (
        daily.groupby("country", as_index=False)
        .agg(
            first_date=("report_date", "min"),
            last_date=("report_date", "max"),
            max_confirmed=("confirmed", "max"),
            total_new_cases=("new_cases", "sum"),
            observation_days=("report_date", "count"),
        )
        .sort_values("max_confirmed", ascending=False)
    )
    logger.info("transform_summary rows=%s", len(summary))
    return summary.reset_index(drop=True)