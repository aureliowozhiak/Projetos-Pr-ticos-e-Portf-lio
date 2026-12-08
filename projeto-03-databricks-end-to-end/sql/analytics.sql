-- Example Spark SQL / Databricks SQL against gold tables

-- Revenue by category
SELECT category, ROUND(SUM(revenue), 2) AS revenue, SUM(orders) AS orders
FROM daily_sales
GROUP BY category
ORDER BY revenue DESC;

-- Top customers
SELECT customer_id, orders, ROUND(lifetime_revenue, 2) AS lifetime_revenue
FROM customer_metrics
ORDER BY lifetime_revenue DESC
LIMIT 10;

-- Channel mix
SELECT channel, ROUND(SUM(revenue), 2) AS revenue
FROM daily_sales
GROUP BY channel
ORDER BY revenue DESC;