# Power BI dashboard

Download and open [StockPriceAnalysis.pbix](https://github.com/triparnach/stock-price-analysis-powerbi/raw/refs/heads/main/PowerBI/StockPriceAnalysis.pbix) in Power BI Desktop for the ready-to-view native report. It contains an embedded market-data snapshot through **December 4, 2026**. The editable [StockPriceAnalysis.pbip](StockPriceAnalysis.pbip) source project reads the public, versioned CSVs in this repository.

The companion [interactive browser dashboard](https://triparnach.github.io/stock-price-analysis-powerbi/) lets recruiters explore the same analysis without installing Power BI Desktop.

## Dashboard pages

- **Market Overview** — company and date slicers, latest close, return and volatility cards, adjusted close with 20/200-day averages, and volume comparison.
- **Returns & Frequency** — weekly and monthly price and volume comparisons.

## Refreshing the data

1. From the project root, run `python scripts/refresh_data.py --tickers AAPL MSFT --start 2021-01-01`.
2. Commit the updated CSV files in `data/processed/` to the public GitHub repository.
3. Open `StockPriceAnalysis.pbip` in Power BI Desktop and select **Refresh**. The M queries read the raw GitHub CSV URLs configured in the semantic model.

The PBIP source reads from this repository's `main` branch. If you fork the repository or rename the branch, update the raw GitHub URLs in the semantic model's `definition/tables/` files. After refreshing, save/export a new PBIX if you want an updated snapshot file. No API key is needed for Yahoo Finance downloads.

## Power BI measures

`Measures.dax` contains the equivalent DAX measures for the dashboard. Rolling averages and daily returns are also prepared in Python so the detail charts match the time-series analysis notebook.
