-- Use one seller per order. Compare volume and rate within each origin.
WITH lanes AS (
    SELECT origin,destination,COUNT(*) AS eligible,SUM(delay_days>=7) AS severe,
           AVG(delay_days>=7) AS severe_rate,AVG(delay_days>0) AS late_rate,
           SUM(delay_days) AS delay_days
    FROM v_eligible WHERE sellers=1 GROUP BY origin,destination
)
SELECT origin||' to '||destination AS route,eligible,severe,severe_rate,late_rate,delay_days,
       RANK() OVER(PARTITION BY origin ORDER BY severe DESC) AS rank_in_origin,
       1.0*severe/NULLIF(SUM(severe) OVER(PARTITION BY origin),0) AS origin_severe_share,
       eligible>=500 AS volume_screen
FROM lanes ORDER BY severe DESC,eligible DESC,route;
