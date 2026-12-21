-- Report both denominators because many reviews precede delivery.
WITH feedback AS (
    SELECT *,review_answer_timestamp>=receipt_timestamp AS after_receipt
    FROM v_eligible
)
SELECT delivery_group,COUNT(*) AS orders,COUNT(review_score) AS reviews,
       AVG(review_score) AS mean_score,SUM(review_score<=2) AS low_scores,
       AVG(review_score<=2) AS low_rate,1.0*COUNT(review_score)/COUNT(*) AS coverage,
       COUNT(review_score) FILTER(WHERE after_receipt) AS after_delivery_reviews,
       AVG(review_score<=2) FILTER(WHERE after_receipt) AS after_delivery_low_rate
FROM feedback GROUP BY delivery_group ORDER BY MIN(delay_days);
