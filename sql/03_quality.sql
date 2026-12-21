-- Count anomalies without deleting the underlying orders.
SELECT status, COUNT(*) AS orders, SUM(receipt_day IS NULL) AS missing_receipts,
       SUM(goods_cents IS NULL) AS missing_items, SUM(paid_cents IS NULL) AS missing_payments,
       COUNT(gap_cents) AS comparable_payments, COUNT(*) FILTER (WHERE ABS(gap_cents)>1) AS gaps_over_one_cent,
       COUNT(*) FILTER (WHERE receipt_day<purchase_day OR handoff_day>receipt_day
                       OR handoff_day<purchase_day) AS date_sequence_flags
FROM fact_orders GROUP BY status ORDER BY orders DESC;
