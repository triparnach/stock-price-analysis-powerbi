# Stock Price Analysis & Power BI Dashboard

Download real historical market prices, analyze them with Pandas time-series tools, and explore the results in an interactive Power BI report.

**[Open the interactive browser dashboard](https://triparnach.github.io/stock-price-analysis-powerbi/)** · **[Download the Power BI Desktop report (.pbix)](https://github.com/triparnach/stock-price-analysis-powerbi/raw/refs/heads/main/PowerBI/StockPriceAnalysis.pbix)** · **[Browse the editable Power BI project](PowerBI/StockPriceAnalysis.pbip)**

This repository includes the native Power BI Desktop report and its editable PBIP source. The PBIX opens with an embedded data snapshot through **December 4, 2026**; the PBIP source reads the public CSV files for refresh. The browser dashboard is a live portfolio preview for visitors without Power BI Desktop.

![Stock dashboard preview](docs/assets/stock-analysis-dashboard.png)

**Roadmap project:** [Stock Price Analysis](https://roadmap.sh/projects/stock-price-analysis)  
**Power BI project:** [`PowerBI/StockPriceAnalysis.pbip`](PowerBI/StockPriceAnalysis.pbip)

## What is included

- Historical OHLC, adjusted close, and volume data for Apple (`AAPL`) and Microsoft (`MSFT`), downloaded from Yahoo Finance.
- Daily, Friday-ending weekly, and month-ending summaries.
- Daily percentage returns, 20-day and 200-day moving averages, and drawdown.
- Calendar and company dimensions prepared for a Power BI star schema.
- An analysis notebook with close-price, moving-average, and volume charts.
- A ready-to-open Power BI Desktop report (`.pbix`) and editable source project (`.pbip`), plus DAX measures and refresh notes.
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

1. Download the [Power BI Desktop report (.pbix)](https://github.com/triparnach/stock-price-analysis-powerbi/raw/refs/heads/main/PowerBI/StockPriceAnalysis.pbix) and open it in Power BI Desktop for Windows.
2. Explore the **Market Overview** and **Returns & Frequency** pages. Use the company and date slicers to filter the charts.
3. The PBIX contains an embedded snapshot through **December 4, 2026**, so its visuals open immediately.
4. To edit the model or refresh data, open the [PBIP source project](PowerBI/StockPriceAnalysis.pbip). It reads public CSV files and needs no API keys.

For current data, run the Python refresh command above, push the updated CSVs to `main`, then open the PBIP source project and choose **Refresh** in Power BI Desktop. Save or export a new PBIX after refreshing if you want an updated downloadable snapshot. See [`PowerBI/README.md`](PowerBI/README.md) for details.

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
