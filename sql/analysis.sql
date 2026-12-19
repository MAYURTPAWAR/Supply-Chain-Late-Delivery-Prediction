-- Expected table: supply_chain_orders
-- Adapt quoted identifiers to your SQL dialect if needed.

-- 1. Late-delivery rate by shipping mode
SELECT
    "Shipping Mode" AS shipping_mode,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN "Late_delivery_risk" = 1 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN "Late_delivery_risk" = 1 THEN 1 ELSE 0 END)
          / NULLIF(COUNT(*), 0), 2) AS late_delivery_pct
FROM supply_chain_orders
GROUP BY "Shipping Mode"
ORDER BY late_delivery_pct DESC;

-- 2. Late-delivery rate by market and region
SELECT
    Market,
    "Order Region" AS order_region,
    COUNT(*) AS orders,
    ROUND(100.0 * AVG(CASE WHEN "Late_delivery_risk" = 1 THEN 1.0 ELSE 0.0 END), 2)
        AS late_delivery_pct
FROM supply_chain_orders
GROUP BY Market, "Order Region"
ORDER BY late_delivery_pct DESC;

-- 3. Categories with the highest late-order volume
SELECT
    "Category Name" AS category_name,
    COUNT(*) AS orders,
    SUM(CASE WHEN "Late_delivery_risk" = 1 THEN 1 ELSE 0 END) AS late_orders
FROM supply_chain_orders
GROUP BY "Category Name"
ORDER BY late_orders DESC
FETCH FIRST 10 ROWS ONLY;

-- 4. Average scheduled shipping days by shipping mode
SELECT
    "Shipping Mode" AS shipping_mode,
    ROUND(AVG("Days for shipment (scheduled)"), 2) AS avg_scheduled_days
FROM supply_chain_orders
GROUP BY "Shipping Mode"
ORDER BY avg_scheduled_days;
