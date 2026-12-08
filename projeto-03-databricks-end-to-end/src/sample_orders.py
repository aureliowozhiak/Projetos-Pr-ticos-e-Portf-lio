"""Generate reproducible ecommerce order events for the lakehouse demo."""

from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

STATUSES = ["CREATED", "PAID", "SHIPPED", "CANCELLED", "REFUNDED"]
CATEGORIES = ["electronics", "fashion", "home", "sports", "books"]
CHANNELS = ["web", "mobile", "store"]


def generate_orders(n: int = 1000, seed_day: str = "2024-01-01") -> list[dict]:
    base = datetime.fromisoformat(seed_day).replace(tzinfo=timezone.utc)
    rows: list[dict] = []
    for i in range(1, n + 1):
        ts = base + timedelta(hours=i % 24, days=(i // 40))
        status = STATUSES[i % len(STATUSES)]
        # Inject a few dirty values for silver cleaning
        amount = round((i % 50 + 1) * 3.75, 2)
        if i % 111 == 0:
            amount = -1.0
        customer = f"C{(i % 120) + 1:04d}"
        if i % 97 == 0:
            customer = ""
        rows.append(
            {
                "order_id": f"O{i:06d}",
                "customer_id": customer,
                "order_ts": ts.isoformat(),
                "category": CATEGORIES[i % len(CATEGORIES)],
                "channel": CHANNELS[i % len(CHANNELS)],
                "status": status,
                "amount": amount,
                "quantity": (i % 5) + 1,
            }
        )
    # Duplicate one event for silver dedupe
    rows.append(rows[10])
    return rows


def write_landing_csv(landing_dir: Path, n: int = 1000) -> Path:
    landing_dir.mkdir(parents=True, exist_ok=True)
    path = landing_dir / "orders_batch_001.csv"
    rows = generate_orders(n=n)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path