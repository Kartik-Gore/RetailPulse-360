-- A day is a purchase occasion. Only include shoppers with 90 days of follow-up.
WITH days AS (
    SELECT DISTINCT shopper_id,purchase_day FROM v_delivered
), events AS (
    SELECT shopper_id,purchase_day,
           ROW_NUMBER() OVER w AS sequence,
           LEAD(purchase_day) OVER w AS next_day
    FROM days WINDOW w AS (PARTITION BY shopper_id ORDER BY purchase_day)
), firsts AS (
    SELECT substr(purchase_day,1,7) AS cohort,
           COALESCE(julianday(next_day)-julianday(purchase_day),999999) AS days_to_repeat
    FROM events WHERE sequence=1
      AND purchase_day<=date((SELECT MAX(purchase_day) FROM v_delivered),'-90 days')
)
SELECT cohort,COUNT(*) AS shoppers,SUM(days_to_repeat<=30) AS repeat_30d,
       SUM(days_to_repeat<=60) AS repeat_60d,SUM(days_to_repeat<=90) AS repeaters,
       AVG(days_to_repeat<=90) AS rate
FROM firsts GROUP BY cohort ORDER BY cohort;
