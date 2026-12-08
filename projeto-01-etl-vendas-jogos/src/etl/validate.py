"""Data quality validation for raw extracts.

Hard failures block the pipeline. Soft issues are reported and cleaned downstream.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import pandas as pd

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Raised when hard validation gates fail."""


@dataclass
class ValidationReport:
    row_count: int
    duplicate_rows: int
    null_counts: dict[str, int] = field(default_factory=dict)
    negative_sales_rows: int = 0
    invalid_year_rows: int = 0
    null_name_count: int = 0
    null_platform_count: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0

    @property
    def is_acceptable(self) -> bool:
        return self.ok


def validate_raw(df: pd.DataFrame) -> ValidationReport:
    report = ValidationReport(
        row_count=len(df),
        duplicate_rows=int(df.duplicated().sum()),
        null_counts={col: int(df[col].isna().sum()) for col in df.columns},
        null_name_count=int(df["Name"].isna().sum()) if "Name" in df.columns else 0,
        null_platform_count=int(df["Platform"].isna().sum()) if "Platform" in df.columns else 0,
    )

    if report.row_count == 0:
        report.errors.append("Raw dataset is empty")

    if report.null_name_count:
        report.errors.append(f"Found {report.null_name_count} rows with null Name")
    if report.null_platform_count:
        report.errors.append(f"Found {report.null_platform_count} rows with null Platform")

    sales_cols = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]
    neg = int((df[sales_cols].fillna(0) < 0).any(axis=1).sum())
    report.negative_sales_rows = neg
    if neg:
        report.warnings.append(f"Found {neg} rows with negative sales (will be clipped)")

    years = pd.to_numeric(df["Year"], errors="coerce")
    invalid_year = int(((years < 1980) | (years > 2030)).fillna(False).sum())
    report.invalid_year_rows = invalid_year
    if invalid_year:
        report.warnings.append(f"Found {invalid_year} rows with invalid Year (will be nulled)")

    if report.duplicate_rows:
        report.warnings.append(f"Found {report.duplicate_rows} duplicate rows")

    logger.info(
        "validation_report rows=%s duplicates=%s warnings=%s errors=%s",
        report.row_count,
        report.duplicate_rows,
        report.warnings,
        report.errors,
    )

    if not report.ok:
        raise ValidationError("; ".join(report.errors))

    return report
