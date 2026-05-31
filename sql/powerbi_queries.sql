-- Power BI Connection Queries
-- Copy these into Power BI to connect to your data warehouse

-- 1. Executive KPIs
SELECT
    COUNT(DISTINCT order_id) as total_orders,
    COUNT(DISTINCT customer_id) as total_customers,
    ROUND(SUM(revenue)::NUMERIC, 2) as total_revenue,
    ROUND(AVG(revenue)::NUMERIC, 2) as avg_order_value
FROM fact_sales;

-- 2. Monthly Revenue Trend
SELECT
    dt.year,
    dt.month,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as monthly_revenue,
    COUNT(DISTINCT fs.order_id) as monthly_orders
FROM fact_sales fs
JOIN dim_time dt ON fs.order_date = dt.date_id
GROUP BY dt.year, dt.month
ORDER BY dt.year, dt.month;

-- 3. Revenue by Category
SELECT
    dp.product_category_name,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as category_revenue,
    COUNT(DISTINCT fs.order_id) as orders,
    COUNT(DISTINCT fs.customer_id) as unique_customers
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dp.product_category_name
ORDER BY category_revenue DESC;

-- 4. Top 10 Categories
SELECT
    dp.product_category_name,
    COUNT(*) as transaction_count,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as total_revenue
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dp.product_category_name
ORDER BY total_revenue DESC
LIMIT 10;

-- 5. Top Cities
SELECT
    dc.customer_city,
    COUNT(DISTINCT fs.order_id) as orders,
    COUNT(DISTINCT fs.customer_id) as customers,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as city_revenue
FROM fact_sales fs
JOIN dim_customer dc ON fs.customer_id = dc.customer_id
GROUP BY dc.customer_city
ORDER BY orders DESC
LIMIT 15;

-- 6. Orders by State
SELECT
    dc.customer_state,
    COUNT(DISTINCT fs.order_id) as orders,
    COUNT(DISTINCT fs.customer_id) as customers,
    ROUND(AVG(fs.revenue)::NUMERIC, 2) as avg_order_value
FROM fact_sales fs
JOIN dim_customer dc ON fs.customer_id = dc.customer_id
GROUP BY dc.customer_state
ORDER BY orders DESC;

-- 7. Customer Distribution
SELECT
    'Total Customers' as metric,
    COUNT(DISTINCT customer_id) as value
FROM dim_customer
UNION ALL
SELECT
    'Active Customers',
    COUNT(DISTINCT customer_id)
FROM fact_sales;

-- 8. Top Products by Revenue
SELECT
    dp.product_id,
    dp.product_category_name,
    COUNT(*) as sales_count,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as product_revenue,
    ROUND(AVG(fs.revenue)::NUMERIC, 2) as avg_sale_value
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dp.product_id, dp.product_category_name
ORDER BY product_revenue DESC
LIMIT 20;

-- 9. Category Performance
SELECT
    dp.product_category_name,
    COUNT(DISTINCT fs.order_id) as orders,
    COUNT(DISTINCT fs.customer_id) as customers,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as revenue,
    ROUND(SUM(fs.revenue)::NUMERIC / (SELECT SUM(revenue) FROM fact_sales) * 100, 2) as revenue_pct,
    ROUND(AVG(fs.revenue)::NUMERIC, 2) as avg_order_value
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dp.product_category_name
ORDER BY revenue DESC;

-- 10. Revenue Contribution %
SELECT
    dp.product_category_name,
    ROUND(SUM(fs.revenue)::NUMERIC, 2) as category_revenue,
    ROUND(SUM(fs.revenue)::NUMERIC / (SELECT SUM(revenue) FROM fact_sales) * 100, 2) as pct_of_total
FROM fact_sales fs
JOIN dim_product dp ON fs.product_id = dp.product_id
GROUP BY dp.product_category_name
ORDER BY category_revenue DESC;
