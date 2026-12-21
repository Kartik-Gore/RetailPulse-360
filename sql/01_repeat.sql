-- One row per shopper after grouping. Try changing the threshold below.
WITH shopper_orders AS (
    SELECT c.customer_unique_id, COUNT(*) AS purchases
    FROM orders AS o
    JOIN customers AS c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT SUM(purchases) AS delivered_orders,
       COUNT(*) AS shoppers,
       SUM(CASE WHEN purchases >= 2 THEN 1 ELSE 0 END) AS repeat_shoppers,
       ROUND(100.0 * AVG(CASE WHEN purchases >= 2 THEN 1 ELSE 0 END), 2)
           AS repeat_pct
FROM shopper_orders;
