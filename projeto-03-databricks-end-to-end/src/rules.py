"""Pure business rules shared by Spark jobs and host-side unit tests."""

from __future__ import annotations

VALID_STATUSES = {"CREATED", "PAID", "SHIPPED", "CANCELLED", "REFUNDED"}


def is_valid_amount(amount: float | None) -> bool:
    return amount is not None and amount >= 0


def is_valid_customer(customer_id: str | None) -> bool:
    return bool(customer_id and str(customer_id).strip())


def is_valid_status(status: str | None) -> bool:
    return status in VALID_STATUSES


def is_revenue_status(status: str) -> bool:
    return status in {"PAID", "SHIPPED"}