-- Dimensional model for video game sales analytics
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS analytics.dim_platform (
    platform_id   SERIAL PRIMARY KEY,
    platform_code VARCHAR(20) NOT NULL UNIQUE,
    platform_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS analytics.dim_genre (
    genre_id   SERIAL PRIMARY KEY,
    genre_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS analytics.dim_publisher (
    publisher_id   SERIAL PRIMARY KEY,
    publisher_name VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS analytics.dim_year (
    year_id    INTEGER PRIMARY KEY,
    year_label VARCHAR(10) NOT NULL
);

CREATE TABLE IF NOT EXISTS analytics.dim_game (
    game_id    SERIAL PRIMARY KEY,
    rank_id    INTEGER,
    game_name  VARCHAR(255) NOT NULL,
    genre_id   INTEGER REFERENCES analytics.dim_genre(genre_id),
    UNIQUE (game_name, genre_id)
);

CREATE TABLE IF NOT EXISTS analytics.fact_sales (
    sales_id      BIGSERIAL PRIMARY KEY,
    game_id       INTEGER NOT NULL REFERENCES analytics.dim_game(game_id),
    platform_id   INTEGER NOT NULL REFERENCES analytics.dim_platform(platform_id),
    publisher_id  INTEGER NOT NULL REFERENCES analytics.dim_publisher(publisher_id),
    year_id       INTEGER REFERENCES analytics.dim_year(year_id),
    na_sales      NUMERIC(10, 2) NOT NULL DEFAULT 0,
    eu_sales      NUMERIC(10, 2) NOT NULL DEFAULT 0,
    jp_sales      NUMERIC(10, 2) NOT NULL DEFAULT 0,
    other_sales   NUMERIC(10, 2) NOT NULL DEFAULT 0,
    global_sales  NUMERIC(10, 2) NOT NULL DEFAULT 0,
    loaded_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (game_id, platform_id, publisher_id, year_id)
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_year ON analytics.fact_sales(year_id);
CREATE INDEX IF NOT EXISTS idx_fact_sales_platform ON analytics.fact_sales(platform_id);
CREATE INDEX IF NOT EXISTS idx_fact_sales_genre_game ON analytics.fact_sales(game_id);

CREATE OR REPLACE VIEW analytics.v_sales_by_platform AS
SELECT
    p.platform_code,
    p.platform_name,
    COUNT(*) AS titles,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm,
    ROUND(AVG(f.global_sales), 2) AS avg_global_sales
FROM analytics.fact_sales f
JOIN analytics.dim_platform p ON p.platform_id = f.platform_id
GROUP BY p.platform_code, p.platform_name
ORDER BY global_sales_mm DESC;

CREATE OR REPLACE VIEW analytics.v_sales_by_genre AS
SELECT
    g.genre_name,
    COUNT(*) AS titles,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_game dg ON dg.game_id = f.game_id
JOIN analytics.dim_genre g ON g.genre_id = dg.genre_id
GROUP BY g.genre_name
ORDER BY global_sales_mm DESC;

CREATE OR REPLACE VIEW analytics.v_top_publishers AS
SELECT
    pub.publisher_name,
    COUNT(*) AS titles,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_publisher pub ON pub.publisher_id = f.publisher_id
GROUP BY pub.publisher_name
ORDER BY global_sales_mm DESC
LIMIT 20;