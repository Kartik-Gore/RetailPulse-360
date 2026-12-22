# RetailPulse 360 | Download the dashboards

[Excel workbook](./RetailPulse-Excel.xlsx) · [Power BI report](./RetailPulse.pbix) · [Project overview](../../README.md)

Select a file and choose **Download raw file** on GitHub. Open the downloaded copy in Microsoft Excel or Power BI Desktop. Both files contain a snapshot of 99,441 orders and work without the original CSVs.

## Try the analysis

- **Excel**. Start on Executive Summary, then open Dashboard. Choose 2017 in the year slicer to see 45,101 orders. Clear it to return to all years. The workbook retains its PivotTables, formulas and charts. The source queries were removed.
- **Power BI**. On Routes, compare SP to RJ with SP to SP. On Reviews, compare the low-rating share with the subset answered at or after receipt. The model uses an embedded snapshot, so refreshing it does not retrieve new orders.

## Data and reuse

Source © Olist, [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). The adapted data is shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Credit Olist, indicate changes and share adaptations under the same license for noncommercial use.

These educational copies retain order-level information. Excel replaces source identifiers with random labels and reduces timestamps to dates. Power BI uses selected fields and a review timing category in place of exact timestamps. The two files omit local source paths and use different row orders. Treat the records as potentially linkable to the public dataset.
