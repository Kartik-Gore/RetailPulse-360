-- Use a calendar spine so LAG means previous calendar month.
-- The absent month is unknown. Do not convert it into a zero-sales month.
WITH RECURSIVE calendar(d) AS (
    SELECT MIN(month)||'-01' FROM fact_orders
    UNION ALL SELECT date(d,'+1 month') FROM calendar
    WHERE d<(SELECT MAX(month)||'-01' FROM fact_orders)
), totals AS (
    SELECT month, COUNT(*) AS orders,
           SUM(CASE WHEN status='delivered' THEN goods_cents END) AS cents,
           COUNT(delay_days) AS eligible, AVG(delay_days>0) AS late_rate,
           AVG(delay_days>=7) AS severe_rate, AVG(delivery_days) AS mean_days
    FROM fact_orders GROUP BY month
), series AS (
    SELECT substr(d,1,7) AS period,t.*,
           LAG(cents) OVER w AS prior,
           CASE WHEN COUNT(cents) OVER w=3 THEN SUM(cents) OVER w END AS trailing
    FROM calendar LEFT JOIN totals t ON t.month=substr(d,1,7)
    WINDOW w AS (ORDER BY d ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
)
SELECT period AS month,orders,cents/100.0 AS delivered_gmv_brl,eligible,late_rate,severe_rate,mean_days,
       ROUND(1.0*cents/NULLIF(prior,0)-1,6) AS gmv_growth, trailing/100.0 AS trailing_3m_gmv_brl,
       CASE WHEN orders IS NULL THEN 'no observations'
            WHEN period BETWEEN '2017-01' AND '2018-08' THEN 'core' ELSE 'sparse boundary' END AS coverage
FROM series ORDER BY period;
