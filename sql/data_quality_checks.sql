-- Data Quality Checks
-- Run these queries regularly to monitor data integrity

-- 1. Null Value Checks
SELECT 'Fact Sales - Null Revenue' as check_name, COUNT(*) as issue_count
FROM fact_sales
WHERE revenue IS NULL
UNION ALL
SELECT 'Fact Sales - Null Customer ID', COUNT(*)
FROM fact_sales
WHERE customer_id IS NULL
UNION ALL
SELECT 'Fact Sales - Null Product ID', COUNT(*)
FROM fact_sales
WHERE product_id IS NULL
UNION ALL
SELECT 'Fact Sales - Null Order Date', COUNT(*)
FROM fact_sales
WHERE order_date IS NULL
UNION ALL
SELECT 'Dim Customer - Null Customer ID', COUNT(*)
FROM dim_customer
WHERE customer_id IS NULL
UNION ALL
SELECT 'Dim Product - Null Product ID', COUNT(*)
FROM dim_product
WHERE product_id IS NULL;

-- 2. Negative/Invalid Value Checks
SELECT 'Fact Sales - Negative Revenue' as check_name, COUNT(*) as issue_count
FROM fact_sales
WHERE revenue < 0
UNION ALL
SELECT 'Fact Sales - Zero Revenue', COUNT(*)
FROM fact_sales
WHERE revenue = 0
UNION ALL
SELECT 'Fact Sales - Negative Quantity', COUNT(*)
FROM fact_sales
WHERE quantity < 0;

-- 3. Referential Integrity Checks
SELECT 'Orphaned Customers' as check_name, COUNT(*) as issue_count
FROM fact_sales fs
WHERE NOT EXISTS (SELECT 1 FROM dim_customer dc WHERE dc.customer_id = fs.customer_id)
UNION ALL
SELECT 'Orphaned Products', COUNT(*)
FROM fact_sales fs
WHERE NOT EXISTS (SELECT 1 FROM dim_product dp WHERE dp.product_id = fs.product_id)
UNION ALL
SELECT 'Orphaned Dates', COUNT(*)
FROM fact_sales fs
WHERE NOT EXISTS (SELECT 1 FROM dim_time dt WHERE dt.date_id = fs.order_date);

-- 4. Duplicate Check
SELECT 'Duplicate Orders' as check_name, COUNT(*) - COUNT(DISTINCT order_id) as duplicates
FROM fact_sales
UNION ALL
SELECT 'Duplicate Customers', COUNT(*) - COUNT(DISTINCT customer_id)
FROM dim_customer
UNION ALL
SELECT 'Duplicate Products', COUNT(*) - COUNT(DISTINCT product_id)
FROM dim_product;

-- 5. Completeness Metrics
SELECT 'Fact Sales Completeness' as metric, 
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM stg_order_items), 2) as completeness_pct
FROM fact_sales
UNION ALL
SELECT 'Dim Customer Completeness',
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(DISTINCT customer_id) FROM stg_customers), 2)
FROM dim_customer
UNION ALL
SELECT 'Dim Product Completeness',
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(DISTINCT product_id) FROM stg_products), 2)
FROM dim_product;

-- 6. Date Range Validation
SELECT 
    'Earliest Sales Date' as metric,
    MIN(order_date)::TEXT as value
FROM fact_sales
UNION ALL
SELECT 'Latest Sales Date', MAX(order_date)::TEXT
FROM fact_sales
UNION ALL
SELECT 'Total Days Covered', (MAX(order_date) - MIN(order_date))::TEXT
FROM fact_sales;

-- 7. Statistical Summary
SELECT
    'Fact Sales Average Revenue' as metric,
    ROUND(AVG(revenue)::NUMERIC, 2)::TEXT as value
FROM fact_sales
UNION ALL
SELECT 'Fact Sales Min Revenue', MIN(revenue)::TEXT
FROM fact_sales
UNION ALL
SELECT 'Fact Sales Max Revenue', MAX(revenue)::TEXT
FROM fact_sales
UNION ALL
SELECT 'Fact Sales Std Dev', ROUND(STDDEV(revenue)::NUMERIC, 2)::TEXT
FROM fact_sales;
