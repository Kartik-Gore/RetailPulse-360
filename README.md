# RetailPulse 360

**Where should an e-commerce operations team investigate delivery delays first?**

I analyzed 99,441 orders from Olist in Brazil. Among deliveries from São Paulo to Rio de Janeiro, 193 of 582 orders purchased in March 2018 arrived at least a week late. The following month, that fell to 19 of 550. The similar volumes make these months a useful pair for investigating changes in dispatch, transit and promised delivery windows.

[![Download Excel dashboard (XLSX, 18.6 MB)](portfolio/download-excel.svg)](https://github.com/Kartik-Gore/RetailPulse-360/raw/refs/heads/main/publish/downloads/RetailPulse-Excel.xlsx) &nbsp; [![Download Power BI dashboard (PBIX, 1.3 MB)](portfolio/download-powerbi.svg)](https://github.com/Kartik-Gore/RetailPulse-360/raw/refs/heads/main/publish/downloads/RetailPulse.pbix)

[Open the portfolio](https://retailpulse-360.vercel.app/) · [Download notes and data license](publish/downloads/README.md) · [Python notebook](python/RetailPulse.ipynb) · [SQL queries](sql/README.md) · [Power BI model](powerbi/README.md) · [Validation results](sql/results/validation.csv)

![Power BI shipping routes showing 761 week-long delays from São Paulo to Rio de Janeiro](portfolio/pbi-routes.png)

[Operations overview](portfolio/pbi-overview.png) · [Shipping routes](portfolio/pbi-routes.png) · [Review timing](portfolio/pbi-reviews.png) · [Interactive browser dashboard](https://retailpulse-360.vercel.app/powerbi/Dashboard.html)

The SP to RJ route recorded 761 severe delays in 8,048 deliveries (9.46%). Route analysis covers 95,195 single-seller deliveries. The national figures include another 1,275 deliveries, two of which were at least a week late.

## Explore locally

For the Supabase version, follow the [local setup guide](deploy/README.md) and run **Start-RetailPulse.cmd** on Windows. The same metrics API powers the hosted portfolio.

Open [index.html](index.html) in a browser to try the route chart and follow the links to the interactive dashboard, SQL report and Python findings. If viewing on GitHub, download the repository ZIP and extract it first. The site runs without a server or additional software.

| Question | Result | Evidence |
| --- | --- | --- |
| How often did deliveries arrive on time? | 89,936 of 96,470 dated deliveries (93.23%) | [Delivery checks](python/results/excel_checks.csv) |
| Where did week-long delays concentrate? | SP to RJ accounted for 761 of 3,345 nationwide. Three purchase months accounted for 500 of those 761. | [Monthly route comparison](sql/results/11_route_trend.csv) |
| How much does survey timing matter? | Of 3,252 reviewed week-long delays, only 125 responses came at or after receipt. | [Review analysis](python/results/review_outcomes.csv) |
| How often did shoppers return within 90 days? | 978 of 75,387 shoppers with complete follow-up (1.30%) | [Cohort SQL](sql/06_retention.sql) |

## How I built the analysis

1. **Excel.** I checked order IDs and missing dates, reconciled status totals and built a delivery dashboard with PivotTables. Eight delivered orders had no recorded customer delivery date. I excluded them from punctuality calculations. The downloadable workbook uses replacement IDs and dates without times. The original workbook stays local.
2. **Python.** I aggregated items and payments before joining eight tables, retained the latest review per order and validated the results against Excel. [Analysis and outputs](python/README.md)
3. **SQLite.** I used window functions, a recursive calendar and indexed order data to analyze cohorts, category mix and route performance. All 27 checks passed, including 2,490 comparisons with Python. [SQL model](sql/02_model.sql)
4. **Power BI.** I designed three report pages with 24 measures. I refreshed the SQL export in Power BI Desktop and checked all three pages. Filtering Overview to 2017 returned 45,101 orders. Clearing the filter restored 99,441.

## Reproduce the results

Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and extract the original CSVs into a folder named `data` at the repository root. Run these commands from the root with Python 3.12 and SQLite 3.37 or later.

```sh
python -m pip install -r python/requirements.txt
python python/analysis.py
python python/verify.py
python sql/build.py
python sql/report.py
python powerbi/refresh_preview.py
python powerbi/configure_model.py
```

Open [RetailPulse.pbip](powerbi/RetailPulse.pbip) in Power BI Desktop and refresh to load the local export. The setup script creates the machine-specific model file if missing. The website case study and notebook outputs describe the original Olist snapshot.

## Decision and limits

Test proactive tracking on overdue SP to RJ shipments against usual handling. Compare the share still outstanding at the start of day seven and support contacts per 100 orders. No change in costs, delivery time or satisfaction is claimed.

Route comparisons use single-seller deliveries and approximate origin from the seller’s registered state. The data do not identify a specific carrier. The first and last months have sparse coverage. Delivered merchandise value excludes freight and does not represent profit.

## Attribution

Source data © Olist, [Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). This educational analysis aggregates and transforms the original records. Review the source terms before reuse. The Power BI base theme comes from [Microsoft Fabric samples](https://github.com/microsoft/fabric-samples).
