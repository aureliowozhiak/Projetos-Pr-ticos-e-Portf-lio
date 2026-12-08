-- Analytical queries for video game sales warehouse

-- 1) Top platforms by global sales
SELECT * FROM analytics.v_sales_by_platform LIMIT 10;

-- 2) Genre performance
SELECT * FROM analytics.v_sales_by_genre;

-- 3) Top publishers
SELECT * FROM analytics.v_top_publishers;

-- 4) Yearly sales trend
SELECT
    y.year_id,
    COUNT(*) AS titles,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm,
    ROUND(SUM(f.na_sales), 2) AS na_sales_mm,
    ROUND(SUM(f.eu_sales), 2) AS eu_sales_mm,
    ROUND(SUM(f.jp_sales), 2) AS jp_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_year y ON y.year_id = f.year_id
GROUP BY y.year_id
ORDER BY y.year_id;

-- 5) Regional mix by platform (share of global)
SELECT
    p.platform_code,
    ROUND(SUM(f.na_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS na_pct,
    ROUND(SUM(f.eu_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS eu_pct,
    ROUND(SUM(f.jp_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS jp_pct,
    ROUND(SUM(f.other_sales) / NULLIF(SUM(f.global_sales), 0) * 100, 1) AS other_pct,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_platform p ON p.platform_id = f.platform_id
GROUP BY p.platform_code
HAVING SUM(f.global_sales) > 5
ORDER BY global_sales_mm DESC;

-- 6) Multi-platform franchises
SELECT
    dg.game_name,
    COUNT(DISTINCT f.platform_id) AS platforms,
    ROUND(SUM(f.global_sales), 2) AS global_sales_mm
FROM analytics.fact_sales f
JOIN analytics.dim_game dg ON dg.game_id = f.game_id
GROUP BY dg.game_name
HAVING COUNT(DISTINCT f.platform_id) > 1
ORDER BY global_sales_mm DESC
LIMIT 15;
