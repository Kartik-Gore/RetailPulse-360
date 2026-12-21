# RetailPulse 360 | Advanced SQL

**Which shipments deserve a closer look?** On the São Paulo to Rio de Janeiro route, 500 of the 761 week-long delays came from three purchase months. In March 2018, 193 of 582 eligible orders were delayed by a week or more. In April, 19 of 550 were. Compare seller mix, promised windows and transit times before attributing the change to a carrier.

## Open or reproduce

- Open [SQL_Report.html](SQL_Report.html) locally for three business findings. Expand the SQL under each finding.
- Double-click **Explore_SQL.cmd** to run a report from the read-only menu. Enter 11 for route performance. The menu previews 15 rows. The exports contain all rows.
- Double-click **Run_SQL.cmd** to rebuild the local database and outputs. Close any program holding a lock on the generated database or CSVs first.
- To practice SQL, open `sql/local/retailpulse_analytics.sqlite` in a SQLite editor. Run the SELECT queries individually. The original two-table practice database stays unchanged.

The SQL uses SQLite 3.37 or newer. Python 3.10+ handles loading, testing and exporting with standard-library modules. This run used SQLite 3.50.4. On another computer, extract the [Olist CSV files](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into the project's data folder. From the project root run

```sh
python sql/build.py
python sql/report.py
python sql/explore.py 11
```

## How the model works

Eight source tables feed the model. State-level analysis uses the seller and customer tables directly, so geolocation points are unnecessary.

```text
products + translation + sellers + order_items -> v_lines -> v_baskets
order_payments -----------------------------------------> v_payments
order_reviews ------------------------------------------> v_latest_review
orders + customers + the three order-level views --------> fact_orders
                                                            |-- v_delivered
                                                            |-- v_eligible
                                                            |-- rpt_* reports
```

Each fact row represents one order. Every payment and item contributes once. The latest review wins by answer timestamp, review ID and source row. An order without a dated delivery retains a null delay. A qualifying order with zero delay arrived on time. Eligibility uses calendar days. The dashboard's historical KPIs and these results use all available dates.

## Query guide

| File | Business question | SQL technique |
| --- | --- | --- |
| [01](01_repeat.sql) | How many shoppers returned during the observed period? | Grouping and conditional aggregation |
| [02](02_model.sql) | How can several items and payments coexist without inflating totals? | Grain checks, views, ROW_NUMBER, ordinary and partial indexes |
| [03](03_quality.sql) | Which missing dates and payment gaps merit review? | FILTER and null handling |
| [04](04_monthly.sql) | Which changes reflect adjacent months? | Recursive calendar, LAG and three-month window |
| [05](05_category_mix.sql) | How many categories account for 80% of sales? | DENSE_RANK and cumulative sums |
| [06](06_retention.sql) | How many shoppers return by days 30, 60 and 90? | LEAD and a common observation window |
| [07](07_segments.sql) | Which customer groups contribute the most value? | Recency, frequency, monetary value and CUME_DIST |
| [08](08_routes.sql) | Where do severe delays concentrate? | Ranking within each seller state |
| [09](09_reviews.sql) | How does survey timing change low-score rates? | Conditional denominators |
| [10](10_seller_screen.sql) | Which sellers warrant further investigation? | Route and month benchmarks using window averages |
| [11](11_route_trend.sql) | When did the SP to RJ backlog peak? | Monthly contribution and rank |

For example, run this against the prepared database to rank the three worst months by severe order count.

```sql
SELECT month, eligible, severe, ROUND(100 * severe_rate, 2) AS severe_pct
FROM rpt_11_route_trend
ORDER BY severe DESC, month
LIMIT 3;
```

## Interpretation and checks

- Use the [validation log](results/validation.csv) to review the 27 checks. Five compare SQL with the Python exports when available. They report SKIPPED if the corresponding reference is absent. The remaining checks use source totals, integrity rules and fixed values for this Olist snapshot.
- SQL reports zero eligible orders for September and October 2018, where the Python left join left the counts blank. The corresponding rates remain null. November 2016 has no observed orders. Do not interpret missing periods as zero activity.
- Delivered merchandise value excludes freight. Category-level order counts can overlap. Money fields ending in `_cents` use integer centavos. Fields ending in `_brl` use reais. Rates and shares are fractions except `repeat_pct`, which uses a 0 to 100 scale.
- The retention horizon starts with a shopper's first observed delivered purchase. Same-day purchases count once for the 90-day analysis. The all-history repeat query counts distinct orders, including same-day purchases. The groups and observation periods differ.
- Seller screening uses single-seller deliveries, at least 100 orders per seller, and a route-month baseline that includes the seller itself. Small groups and product differences can affect results. Use this for investigation only.
- The local folder is excluded from Git. It contains the generated database, seller-level screening and **fact_orders.csv** for Power BI. Import order and shopper IDs as text, dates as dates and currency fields as whole centavos. Exclude order-level and seller-level files from public portfolio uploads.
