-- ==========================================================================
-- Customer Sales ETL - Business Analytics Queries
-- Target: database/sales.db  (table: sales)
-- Run with: sqlite3 database/sales.db < sql/analysis.sql
-- ==========================================================================

-- 1. Total Revenue --------------------------------------------------------- --
SELECT ROUND(SUM(TotalAmount), 2) AS total_revenue
FROM sales;

-- 2. Monthly Revenue ------------------------------------------------------- --
SELECT strftime('%Y-%m', OrderDate) AS month,
       ROUND(SUM(TotalAmount), 2)   AS revenue,
       COUNT(*)                     AS orders
FROM sales
GROUP BY month
ORDER BY month;

-- 3. Top 10 Customers by Revenue ------------------------------------------- --
SELECT CustomerName,
       COUNT(*)                   AS orders,
       ROUND(SUM(TotalAmount), 2) AS revenue
FROM sales
GROUP BY CustomerName
ORDER BY revenue DESC
LIMIT 10;

-- 4. Top Products by Revenue ----------------------------------------------- --
SELECT Product,
       SUM(Quantity)              AS units_sold,
       ROUND(SUM(TotalAmount), 2) AS revenue
FROM sales
GROUP BY Product
ORDER BY revenue DESC;

-- 5. Revenue by State ------------------------------------------------------ --
SELECT State,
       ROUND(SUM(TotalAmount), 2) AS revenue,
       COUNT(*)                   AS orders
FROM sales
GROUP BY State
ORDER BY revenue DESC;

-- 6. Revenue by Category --------------------------------------------------- --
SELECT Category,
       ROUND(SUM(TotalAmount), 2) AS revenue,
       COUNT(*)                   AS orders
FROM sales
GROUP BY Category
ORDER BY revenue DESC;

-- 7. Average Order Value --------------------------------------------------- --
SELECT ROUND(AVG(TotalAmount), 2) AS average_order_value
FROM sales;

-- 8. Payment Method Distribution ------------------------------------------- --
SELECT PaymentMethod,
       COUNT(*)                                             AS orders,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM sales), 2) AS pct_of_orders,
       ROUND(SUM(TotalAmount), 2)                           AS revenue
FROM sales
GROUP BY PaymentMethod
ORDER BY orders DESC;
