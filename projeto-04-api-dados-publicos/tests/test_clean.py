from app.ingest.clean import clean_countries
from app.ingest.fetch import sample_countries


def test_clean_countries_sample():
    cleaned = clean_countries(sample_countries())
    assert len(cleaned) == 3
    br = next(c for c in cleaned if c["cca2"] == "BR")
    assert br["name_common"] == "Brazil"
    assert br["population"] > 0
    assert "Portuguese" in (br["languages"] or "")


def test_clean_skips_invalid_and_dupes():
    raw = sample_countries() + [{"cca2": "", "name": {"common": "X"}}] + [sample_countries()[0]]
    cleaned = clean_countries(raw)
    assert len(cleaned) == 3