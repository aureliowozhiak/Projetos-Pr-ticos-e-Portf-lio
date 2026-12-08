"""Generate a reproducible video-game sales sample (Kaggle-compatible schema).

Uses a deterministic RNG so CI and local runs produce the same file without
requiring Kaggle credentials.
"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

PLATFORMS = ["PS4", "X360", "PS3", "Wii", "DS", "PC", "PS2", "XB", "PSP", "GBA", "3DS", "NS"]
GENRES = ["Action", "Sports", "Shooter", "Role-Playing", "Platform", "Racing", "Puzzle", "Adventure", "Fighting", "Strategy"]
PUBLISHERS = [
    "Nintendo",
    "Electronic Arts",
    "Activision",
    "Sony Computer Entertainment",
    "Ubisoft",
    "Take-Two Interactive",
    "THQ",
    "Capcom",
    "Sega",
    "Square Enix",
    "Konami Digital Entertainment",
    "Namco Bandai Games",
]
GAME_SEEDS = [
    "Super Mario",
    "Zelda",
    "FIFA",
    "Call of Duty",
    "Grand Theft Auto",
    "Pokemon",
    "Minecraft",
    "Halo",
    "Final Fantasy",
    "Assassin's Creed",
    "Resident Evil",
    "Street Fighter",
    "Need for Speed",
    "The Sims",
    "Metal Gear",
    "Tekken",
    "Mario Kart",
    "Animal Crossing",
    "Overwatch",
    "Fortnite",
]


def generate_sample(n_rows: int = 500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(1, n_rows + 1):
        base = GAME_SEEDS[(i - 1) % len(GAME_SEEDS)]
        edition = (i - 1) // len(GAME_SEEDS) + 1
        name = f"{base} {edition}" if edition > 1 else base
        platform = PLATFORMS[rng.integers(0, len(PLATFORMS))]
        year = int(rng.integers(2000, 2021))
        genre = GENRES[rng.integers(0, len(GENRES))]
        publisher = PUBLISHERS[rng.integers(0, len(PUBLISHERS))]
        na = float(rng.uniform(0.01, 8.0))
        eu = float(rng.uniform(0.0, 5.0))
        jp = float(rng.uniform(0.0, 3.0))
        other = float(rng.uniform(0.0, 2.0))
        # Intentionally inject a few data-quality issues for the cleaner to fix
        if i % 97 == 0:
            year = None  # type: ignore[assignment]
        if i % 113 == 0:
            publisher = "N/A"
        if i % 131 == 0:
            na = float("nan")
        global_sales = round(
            (0 if pd.isna(na) else na) + eu + jp + other,
            2,
        )
        rows.append(
            {
                "Rank": i,
                "Name": name.strip(),
                "Platform": platform,
                "Year": year,
                "Genre": genre,
                "Publisher": publisher,
                "NA_Sales": round(na, 2) if not pd.isna(na) else np.nan,
                "EU_Sales": round(eu, 2),
                "JP_Sales": round(jp, 2),
                "Other_Sales": round(other, 2),
                "Global_Sales": global_sales,
            }
        )

    # Duplicate a couple of rows to exercise deduplication
    df = pd.DataFrame(rows)
    if len(df) >= 2:
        dup_idx = sorted({min(10, len(df) - 1), min(20, len(df) - 1)})
        df = pd.concat([df, df.iloc[dup_idx]], ignore_index=True)
    return df


def ensure_sample_dataset(path: Path, n_rows: int = 500) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        logger.info("using_existing_raw path=%s", path)
        return path
    df = generate_sample(n_rows=n_rows)
    df.to_csv(path, index=False)
    logger.info("sample_dataset_written path=%s rows=%s", path, len(df))
    return path