# RetailPulse 360 | Python analysis

**Where should the delivery team investigate first?** The São Paulo to Rio de Janeiro route accounted for 761 deliveries at least seven days late. That was 9.46% of its 8,048 eligible single-seller orders and 22.8% of all 3,345 severe delays. The route comparison uses seller registration state as a proxy for shipping origin.

![Long delays by seller and customer state](results/routes.svg)

## Explore the analysis

Open [the standalone report](RetailPulse_Report.html) locally for the decision, the evidence and the proposed pilot. [The notebook](RetailPulse.ipynb) includes the Python steps and saved outputs. [The analysis script](analysis.py) and [report builder](report.py) reproduce the results without Jupyter.

1. Download [Olist's public Brazilian e-commerce data](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and extract the CSVs directly into the project’s data folder. The local project already contains them. Eight tables are used. State-level comparisons do not require geolocation points.
2. On the original Windows computer, double-click Run_Analysis.cmd. For a separate environment, use Python 3.12 and the following commands from the project root.

```shell
python -m pip install -r python/requirements.txt
python python/analysis.py
python python/verify.py
```

The script replaces generated files under python/results and the HTML report. The tests are specific to this Olist snapshot. Use a Jupyter environment with the same dependencies to rerun notebook cells. The notebook is a saved walkthrough of the script. Script edits do not update notebook cells automatically.

## How to read the results

| Output | Unit and purpose |
| --- | --- |
| field_audit.csv, missing_dates.csv | Missing and distinct values by field, plus delivery dates by order status |
| excel_checks.csv | Seven reference totals from the historical Excel analysis, independent of active filters |
| monthly.csv | Purchase month. Delivery rates use dated, delivered orders. Blank rates have no eligible orders |
| categories.csv | Item-level merchandise value for delivered orders in Brazilian reais. Orders spanning multiple categories count in each |
| routes.csv, priority_route.csv | Seller state to buyer state for single-seller orders, plus the priority route split by week-long delay. Median times use valid event sequences |
| review_outcomes.csv | Latest review per order and a sensitivity check using answers submitted after receipt |
| cohorts_90d.csv | First observed delivered purchase month among shoppers with 90 days of follow-up. May 2018 is a partial cohort |
| orders_clean.csv.gz | Local order-level data. Integer currency amounts are in centavos. Blank measurements remain unknown. Keep this file out of version control |

**Data quality decisions.** Item and payment rows are aggregated separately before joining. No orders are dropped because of missing timestamps. The 303 payment discrepancies above one centavo are flagged by payment_gap_cents for investigation. Missing payments remain missing. The seven invalid or missing handoff sequences are excluded only from stage calculations.

**Interpretation.** Only 125 of the 3,252 reviewed orders delayed by a week or more had responses recorded at or after receipt. Survey timing limits what the findings say about satisfaction after arrival. The pilot is a proposal. No causal effect, profit increase or realized savings is claimed.
