# Power BI dashboard

Open `StockPriceAnalysis.pbip` in Power BI Desktop. The report is designed around the included daily price table and supports company and date filtering. The model reads the public, versioned CSV from this repository so another person can open the project without editing a local file path.

For recruiters and visitors who do not have Power BI Desktop, the same project data is also presented in a [public interactive browser dashboard](https://triparnach.github.io/stock-price-analysis-powerbi/). The Power BI report remains the native analysis deliverable in this folder.

## Dashboard pages

- **Market Overview** — company and date slicers, latest close, return and volatility cards, adjusted close with 20/200-day averages, and volume comparison.
- **Returns & Frequency** — daily return and weekly/monthly price comparisons.

## Refreshing the data

1. From the project root, run `python scripts/refresh_data.py --tickers AAPL MSFT --start 2021-01-01`.
2. Commit the updated CSV files in `data/processed/` to the public GitHub repository.
3. In Power BI Desktop, select **Refresh**. The M queries read the raw GitHub CSV URLs configured in the semantic model.

The report's source is the repository's `main` branch. If you fork the repository or rename the branch, update the raw GitHub URLs in the semantic model's `definition/tables/` files. No API key is needed for Yahoo Finance downloads.

## Power BI measures

`Measures.dax` contains the equivalent DAX measures for the dashboard. Rolling averages and daily returns are also prepared in Python so the detail charts match the time-series analysis notebook.
