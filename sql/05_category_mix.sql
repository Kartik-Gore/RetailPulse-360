-- Count an order once within each category. Sum item prices only.
WITH sales AS (
    SELECT category,COUNT(DISTINCT l.order_id) AS orders,COUNT(*) AS items,
           SUM(price_cents) AS cents
    FROM v_lines l JOIN v_delivered d USING(order_id) GROUP BY category
), ranked AS (
    SELECT *,DENSE_RANK() OVER(ORDER BY cents DESC) AS sales_rank,
           SUM(cents) OVER() AS total,
           SUM(cents) OVER(ORDER BY cents DESC,category ROWS UNBOUNDED PRECEDING) AS running
    FROM sales
)
SELECT sales_rank,category,orders,items,cents/100.0 AS gmv_brl,
       1.0*cents/total AS share,1.0*running/total AS cumulative_share,
       (running-cents)<0.80*total AS in_first_80pct
FROM ranked ORDER BY sales_rank,category;
