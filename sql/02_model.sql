-- SQLite 3.37+ | Run after loading the eight source tables with build.py.
-- Enforce the grain before joining. An order may have several items, payment
-- methods or reviews. Joining those raw tables together would multiply sales.
CREATE UNIQUE INDEX ux_customers ON customers(customer_id);
CREATE UNIQUE INDEX ux_orders ON orders(order_id);
CREATE UNIQUE INDEX ux_items ON order_items(order_id,order_item_id);
CREATE UNIQUE INDEX ux_payments ON order_payments(order_id,payment_sequential);
CREATE UNIQUE INDEX ux_products ON products(product_id);
CREATE UNIQUE INDEX ux_sellers ON sellers(seller_id);
CREATE UNIQUE INDEX ux_translation ON translation(product_category_name);
CREATE INDEX ix_reviews ON order_reviews(order_id,review_answer_timestamp DESC,review_id DESC);

-- Sum integer centavos. The importer converts each price before aggregation.
CREATE VIEW v_lines AS
SELECT i.order_id, i.order_item_id, i.product_id, i.seller_id, s.seller_state,
       COALESCE(t.product_category_name_english,'untranslated_or_missing') AS category,
       i.price_cents, i.freight_value_cents
FROM order_items i
JOIN sellers s USING(seller_id)
JOIN products p USING(product_id)
LEFT JOIN translation t USING(product_category_name);

CREATE VIEW v_baskets AS
SELECT order_id, COUNT(*) AS items, COUNT(DISTINCT seller_id) AS sellers,
       CASE WHEN COUNT(DISTINCT seller_id)=1 THEN MIN(seller_id) END AS sole_seller_id,
       CASE WHEN COUNT(DISTINCT seller_state)=1 THEN MIN(seller_state) END AS origin,
       SUM(price_cents) AS goods_cents, SUM(freight_value_cents) AS freight_cents
FROM v_lines GROUP BY order_id;

CREATE VIEW v_payments AS
SELECT order_id, SUM(payment_value_cents) AS paid_cents, COUNT(*) AS payment_rows
FROM order_payments GROUP BY order_id;

CREATE VIEW v_latest_review AS
WITH ranked AS (
    SELECT order_id,review_score,review_answer_timestamp,
           ROW_NUMBER() OVER(PARTITION BY order_id
               ORDER BY review_answer_timestamp DESC, review_id DESC, rowid DESC) AS rn
    FROM order_reviews
)
SELECT order_id,review_score,review_answer_timestamp FROM ranked WHERE rn=1;

-- Persist the order grain for fast, repeated BI queries. NULL means unknown.
CREATE TABLE fact_orders AS
WITH enriched AS (
    SELECT o.order_id, c.customer_unique_id AS shopper_id,c.customer_state AS destination,
           o.order_status AS status, date(o.order_purchase_timestamp) AS purchase_day,
           substr(o.order_purchase_timestamp,1,7) AS month,
           date(o.order_delivered_carrier_date) AS handoff_day,
           o.order_delivered_customer_date AS receipt_timestamp,
           date(o.order_delivered_customer_date) AS receipt_day,
           date(o.order_estimated_delivery_date) AS promised_day,
           b.items,b.sellers,b.sole_seller_id,b.origin,b.goods_cents,b.freight_cents,
           p.paid_cents,p.payment_rows, p.paid_cents-b.goods_cents-b.freight_cents AS gap_cents,
           r.review_score,r.review_answer_timestamp
    FROM orders o JOIN customers c USING(customer_id)
    LEFT JOIN v_baskets b USING(order_id)
    LEFT JOIN v_payments p USING(order_id)
    LEFT JOIN v_latest_review r USING(order_id)
), measured AS (
    SELECT *,
        CASE WHEN status='delivered' AND promised_day IS NOT NULL
             THEN CAST(julianday(receipt_day)-julianday(purchase_day) AS INTEGER) END AS delivery_days,
        CASE WHEN status='delivered'
             THEN MAX(0,CAST(julianday(receipt_day)-julianday(promised_day) AS INTEGER)) END AS delay_days
    FROM enriched
)
SELECT *, CASE WHEN status<>'delivered' THEN 'Not delivered'
               WHEN delay_days IS NULL THEN 'Missing date'
               WHEN delay_days=0 THEN 'On time'
               WHEN delay_days<7 THEN '1-6 days late' ELSE '7+ days late' END AS delivery_group
FROM measured;
CREATE UNIQUE INDEX ux_fact ON fact_orders(order_id);
CREATE INDEX ix_month ON fact_orders(month,status);
CREATE INDEX ix_shopper_day ON fact_orders(shopper_id,purchase_day) WHERE status='delivered';
CREATE INDEX ix_route ON fact_orders(origin,destination) WHERE sellers=1 AND delay_days IS NOT NULL;
CREATE VIEW v_eligible AS SELECT * FROM fact_orders WHERE delay_days IS NOT NULL;
CREATE VIEW v_delivered AS SELECT * FROM fact_orders WHERE status='delivered';
ANALYZE;
