-- Example analytics queries (run after ETL load)

-- 1) Top 10 games by global sales
SELECT
    dg.game_name,
    p.platform_code,
    y.year_label,
    pub.publisher_name,
    f.global_sales
FROM analytics.fact_sales f
JOIN analytics.dim_game dg ON dg.game_id = f.game_id
JOIN analytics.dim_platform p ON p.platform_id = f.platform_id
JOIN analytics.dim_publisher pub ON pub.publisher_id = f.publisher_id
LEFT JOIN analytics.dim_year y ON y.year_id = f.year_id
ORDER BY f.global_sales DESC
LIMIT 10;

-- 2) Sales by platform
SELECT * FROM analytics.v_sales_by_platform LIMIT 15;

-- 3) Sales by genre
SELECT * FROM analytics.v_sales_by_genre;

-- 4) Yearly trend
SELECT
    y.year_label,
    COUNT(*) AS titles,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm,
    ROUND(SUM(f.na_sales), 2) AS na_sales_mm,
    ROUND(SUM(f.eu_sales), 2) AS eu_sales_mm,
    ROUND(SUM(f.jp_sales), 2) AS jp_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_year y ON y.year_id = f.year_id
GROUP BY y.year_label
ORDER BY y.year_label;

-- 5) Regional mix for top publishers
SELECT
    pub.publisher_name,
    ROUND(SUM(f.na_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS na_pct,
    ROUND(SUM(f.eu_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS eu_pct,
    ROUND(SUM(f.jp_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS jp_pct,
    ROUND(SUM(f.other_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS other_pct,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_publisher pub ON pub.publisher_id = f.publisher_id
GROUP BY pub.publisher_name
HAVING SUM(f.global_sales) > 5
ORDER BY global_sales_mm DESC
LIMIT 10;