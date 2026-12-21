-- Within the priority route, quantify the months contributing most to the backlog.
WITH monthly AS (
    SELECT month,COUNT(*) AS eligible,SUM(delay_days>=7) AS severe,
           AVG(delay_days>=7) AS severe_rate,SUM(delay_days) AS delay_days
    FROM v_eligible WHERE sellers=1 AND origin='SP' AND destination='RJ' GROUP BY month
)
SELECT *, 1.0*severe/SUM(severe) OVER() AS share_of_route_cases,
       DENSE_RANK() OVER(ORDER BY severe DESC) AS severity_volume_rank
FROM monthly ORDER BY month;
