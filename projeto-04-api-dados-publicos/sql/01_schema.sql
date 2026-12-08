CREATE SCHEMA IF NOT EXISTS public_data;

CREATE TABLE IF NOT EXISTS public_data.countries (
    country_id      SERIAL PRIMARY KEY,
    cca2            VARCHAR(2) NOT NULL UNIQUE,
    cca3            VARCHAR(3),
    name_common     VARCHAR(150) NOT NULL,
    name_official   VARCHAR(255),
    region          VARCHAR(100),
    subregion       VARCHAR(100),
    capital         VARCHAR(150),
    population      BIGINT,
    area_km2        NUMERIC(14, 2),
    currencies      TEXT,
    languages       TEXT,
    lat             NUMERIC(10, 6),
    lon             NUMERIC(10, 6),
    ingested_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_countries_region ON public_data.countries(region);
CREATE INDEX IF NOT EXISTS idx_countries_name ON public_data.countries(name_common);

CREATE TABLE IF NOT EXISTS public_data.ingest_runs (
    run_id       BIGSERIAL PRIMARY KEY,
    source       VARCHAR(100) NOT NULL,
    status       VARCHAR(30) NOT NULL,
    rows_loaded  INTEGER NOT NULL DEFAULT 0,
    message      TEXT,
    started_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at  TIMESTAMPTZ
);