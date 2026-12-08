from pathlib import Path

import duckdb

from ingest.load_raw import build_order_items, build_orders, main


def test_raw_builders_consistency():
    orders = build_orders()
    items = build_order_items()
    assert set(items["order_id"]).issubset(set(orders["order_id"]))
    assert (items["quantity"] > 0).all()


def test_load_raw_creates_tables(tmp_path: Path, monkeypatch):
    db = tmp_path / "test.duckdb"
    monkeypatch.setenv("DUCKDB_PATH", str(db))
    # Point ROOT dotenv indirectly by chdir
    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    main()
    con = duckdb.connect(str(db))
    n = con.execute("select count(*) from raw.orders").fetchone()[0]
    con.close()
    assert n == 8