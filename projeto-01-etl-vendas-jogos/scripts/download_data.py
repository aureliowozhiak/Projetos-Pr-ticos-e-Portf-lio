"""Prepare raw vgsales dataset without paid services / Kaggle auth."""

from __future__ import annotations

import argparse
import logging
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.etl.sample_data import ensure_sample_dataset, generate_sample

RAW_DIR = ROOT / "data" / "raw"
TARGET = RAW_DIR / "vgsales.csv"

PUBLIC_URLS = [
    "https://raw.githubusercontent.com/GregorUT/vgchartzScrape/master/vgsales.csv",
    "https://raw.githubusercontent.com/datasciencedojo/datasets/master/vgsales.csv",
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
logger = logging.getLogger("download_data")


def try_download(url: str, dest: Path, timeout: int = 30) -> bool:
    try:
        logger.info("Trying download: %s", url)
        req = urllib.request.Request(url, headers={"User-Agent": "portfolio-etl/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            content = response.read()
        if len(content) < 500:
            return False
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
        logger.info("Downloaded %s bytes to %s", len(content), dest)
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("Download failed from %s: %s", url, exc)
        return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare vgsales raw dataset")
    parser.add_argument("--sample-only", action="store_true", help="Force offline sample")
    parser.add_argument("--force", action="store_true", help="Overwrite existing raw file")
    parser.add_argument("--rows", type=int, default=500, help="Sample row count")
    args = parser.parse_args(argv)

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if TARGET.exists() and not args.force and not args.sample_only:
        logger.info("Raw file already exists: %s (use --force to refresh)", TARGET)
        return 0

    if args.sample_only:
        if args.force and TARGET.exists():
            TARGET.unlink()
        ensure_sample_dataset(TARGET, n_rows=args.rows)
        # regenerate even if existed when --force
        if args.force:
            generate_sample(n_rows=args.rows).to_csv(TARGET, index=False)
        logger.info("Installed offline sample: %s", TARGET)
        return 0

    if args.force and TARGET.exists():
        TARGET.unlink()

    for url in PUBLIC_URLS:
        if try_download(url, TARGET):
            return 0

    logger.warning("All public downloads failed — falling back to offline sample")
    generate_sample(n_rows=args.rows).to_csv(TARGET, index=False)
    logger.info("Installed offline sample: %s", TARGET)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
