# Stock Price Analysis & Power BI Dashboard

Download real historical market prices, analyze them with Pandas time-series tools, and explore the results in an interactive Power BI report.

**[Open the interactive browser dashboard](https://triparnach.github.io/stock-price-analysis-powerbi/)** · **[Open the Power BI project](PowerBI/StockPriceAnalysis.pbip)**

The browser dashboard is published for portfolio visitors; the Power BI project is included for review and refresh in Power BI Desktop.

![Stock dashboard preview](docs/assets/stock-analysis-dashboard.png)

**Roadmap project:** [Stock Price Analysis](https://roadmap.sh/projects/stock-price-analysis)  
**Power BI project:** [`PowerBI/StockPriceAnalysis.pbip`](PowerBI/StockPriceAnalysis.pbip)

## What is included

- Historical OHLC, adjusted close, and volume data for Apple (`AAPL`) and Microsoft (`MSFT`), downloaded from Yahoo Finance.
- Daily, Friday-ending weekly, and month-ending summaries.
- Daily percentage returns, 20-day and 200-day moving averages, and drawdown.
- Calendar and company dimensions prepared for a Power BI star schema.
- An analysis notebook with close-price, moving-average, and volume charts.
- A source-controlled Power BI project, DAX measures, and dashboard refresh notes.
- A public interactive browser dashboard with company, date, price-frequency, and price-field filters.
- A visual dashboard preview embedded above so the work is visible directly on this page.

## Run the analysis

From this folder, create a virtual environment and install the dependencies:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Refresh the data tables:

```powershell
python scripts/refresh_data.py --tickers AAPL MSFT --start 2021-01-01
```

The script writes `stock_prices_daily.csv`, `stock_prices_weekly.csv`, `stock_prices_monthly.csv`, `dim_company.csv`, and `dim_date.csv` under `data/processed/`. Add any supported Yahoo Finance symbols with `--tickers`, for example `AAPL MSFT NVDA`.

Open `notebooks/stock_price_analysis.ipynb` in Jupyter to explore the Pandas workflow and plots.

Rebuild the recruiter-facing browser dashboard after refreshing the CSVs:

```powershell
python scripts/build_web_dashboard.py
```

This updates `docs/index.html` and the README preview image. GitHub Actions publishes changes from `docs/` to the live dashboard link above.

## Open the Power BI report

1. Install Power BI Desktop for Windows.
2. Open [`PowerBI/StockPriceAnalysis.pbip`](PowerBI/StockPriceAnalysis.pbip).
3. If prompted, sign in to Power BI Desktop or choose to continue without signing in. The report uses public CSV files and has no API keys.
4. Use the **Company** and **Date** slicers to filter the dashboard; selecting a company or date range cross-filters the charts.

For a fresh data pull, run the Python refresh command above, push the changed CSV files to the repository's `main` branch, then choose **Refresh** in Power BI Desktop. More details are in [`PowerBI/README.md`](PowerBI/README.md).

## Data and calculation notes

- The source is Yahoo Finance through the `yfinance` Python package. This is an educational analysis project, not investment advice. Confirm market-data terms and availability for your use case.
- `auto_adjust=False` preserves the separate adjusted-close series.
- Returns, moving averages, and drawdown use adjusted close. Price display is in the ticker's reported currency (USD for the included US listings).
- Weekly bars use the last available session in each Friday-ending week; monthly bars use the last available session in each month. OHLC values use first/high/low/last, and volume is summed.
- The 20-day and 200-day rolling windows are trading-session windows, not calendar-day windows.

## Project layout

```text
data/processed/       Power BI-ready CSV tables
notebooks/            Guided Pandas analysis notebook
scripts/              Data refresh command
src/                  Download, metrics, resampling, and export logic
PowerBI/              PBIP report, model, theme, measures, and refresh notes
docs/                 Published interactive browser dashboard and visual preview
```

## License

Code is provided for learning and portfolio use. Yahoo Finance market data remains subject to its source terms and should not be redistributed beyond the applicable terms.
