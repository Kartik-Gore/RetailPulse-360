-- Behavioral RFM segmentation at the last delivered purchase date.
-- Frequency is mostly one. Use explicit thresholds instead of splitting tied shoppers into quintiles.
WITH shoppers AS (
    SELECT shopper_id, MAX(purchase_day) AS last_day, COUNT(*) AS frequency,
           SUM(goods_cents) AS monetary FROM v_delivered GROUP BY shopper_id
), features AS (
    SELECT *,CAST(julianday(MAX(last_day) OVER())-julianday(last_day) AS INTEGER) AS recency,
           CUME_DIST() OVER(ORDER BY monetary) AS spend_percentile FROM shoppers
), tagged AS (
    SELECT *,CASE
        WHEN frequency>=2 AND recency<=90 THEN 'Recent repeat'
        WHEN frequency>=2 THEN 'Earlier repeat'
        WHEN spend_percentile>=0.90 THEN 'High spend single'
        WHEN recency<=90 THEN 'Recent single'
        ELSE 'Earlier single' END AS segment
    FROM features
)
SELECT segment,COUNT(*) AS shoppers,SUM(frequency) AS orders,
       ROUND(AVG(recency),1) AS avg_days_since_purchase,
       SUM(monetary)/100.0 AS gmv_brl, ROUND(AVG(monetary)/100.0,2) AS avg_shopper_brl,
       SUM(monetary)*1.0/SUM(SUM(monetary)) OVER() AS gmv_share
FROM tagged GROUP BY segment ORDER BY gmv_brl DESC;
