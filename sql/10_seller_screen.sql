-- Compare each seller to the average severity rate for its route and purchase month.
-- Include routes of every size in the benchmark. This is descriptive and includes the seller itself.
WITH benchmark AS (
    SELECT sole_seller_id, origin,delay_days>=7 AS severe,
           AVG(delay_days>=7) OVER(PARTITION BY origin,destination,month) AS expected
    FROM v_eligible WHERE sellers=1
), summary AS (
    SELECT sole_seller_id,origin,COUNT(*) AS eligible,SUM(severe) AS observed,
           SUM(expected) AS expected_cases,AVG(severe) AS severe_rate
    FROM benchmark GROUP BY sole_seller_id,origin HAVING COUNT(*)>=100
)
SELECT ROW_NUMBER() OVER(ORDER BY observed-expected_cases DESC,sole_seller_id) AS review_order,
       sole_seller_id,origin,eligible,observed,ROUND(expected_cases,2) AS expected,
       ROUND(observed-expected_cases,2) AS excess_cases,severe_rate
FROM summary ORDER BY review_order;
