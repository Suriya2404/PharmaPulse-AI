
-- Analysis 3: Market-wise Revenue Performance

SELECT
    market,
    ROUND(SUM(revenue_inr), 2) AS total_revenue,
    SUM(units_sold) AS total_units_sold,
    SUM(trx_count) AS total_prescriptions
FROM sales
GROUP BY market
ORDER BY total_revenue DESC;
