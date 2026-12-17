
-- PharmaPulse AI
-- Analysis 1: Brand-wise Sales Performance

SELECT
    p.brand_name,
    p.therapeutic_area,
    SUM(s.trx_count) AS total_prescriptions,
    SUM(s.units_sold) AS total_units_sold,
    ROUND(SUM(s.revenue_inr), 2) AS total_revenue
FROM sales s
JOIN products p
    ON s.brand_id = p.brand_id
GROUP BY
    p.brand_name,
    p.therapeutic_area
ORDER BY total_revenue DESC;


-- Analysis 1: Brand-wise Sales Performance

SELECT
    p.brand_name,
    p.therapeutic_area,
    SUM(s.trx_count) AS total_prescriptions,
    SUM(s.units_sold) AS total_units_sold,
    ROUND(SUM(s.revenue_inr), 2) AS total_revenue
FROM sales s
JOIN products p
    ON s.brand_id = p.brand_id
GROUP BY
    p.brand_name,
    p.therapeutic_area
ORDER BY total_revenue DESC;


-- Analysis 2: Monthly Revenue Trends

SELECT
    p.brand_name,
    s.month,
    SUM(s.revenue_inr) AS monthly_revenue
FROM sales s
JOIN products p
    ON s.brand_id = p.brand_id
GROUP BY
    p.brand_name,
    s.month
ORDER BY
    p.brand_name,
    s.month;
