"""Download, transform, and export stock time-series data for Power BI."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd
import yfinance as yf

COMPANIES = {
    "AAPL": {"company": "Apple Inc.", "exchange": "NASDAQ", "currency": "USD"},
    "MSFT": {"company": "Microsoft Corporation", "exchange": "NASDAQ", "currency": "USD"},
    "NVDA": {"company": "NVIDIA Corporation", "exchange": "NASDAQ", "currency": "USD"},
    "GOOGL": {"company": "Alphabet Inc.", "exchange": "NASDAQ", "currency": "USD"},
}
DEFAULT_TICKERS = ["AAPL", "MSFT"]
PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]


def download_prices(
    tickers: Iterable[str] = DEFAULT_TICKERS,
    start: str = "2021-01-01",
    end: str | None = None,
) -> pd.DataFrame:
    """Fetch unadjusted OHLC and adjusted close data from Yahoo Finance."""
    frames: list[pd.DataFrame] = []
    for raw_ticker in tickers:
        ticker = raw_ticker.strip().upper()
        if not ticker:
            continue
        hist = yf.Ticker(ticker).history(
            start=start,
            end=end,
            auto_adjust=False,
            actions=False,
            raise_errors=True,
        )
        if hist.empty:
            raise RuntimeError(f"Yahoo Finance returned no history for {ticker}.")

        # Some Yahoo symbols omit Adj Close. In that case Close is still usable.
        hist = hist.rename_axis("Date").reset_index()
        hist.columns = [str(column[0] if isinstance(column, tuple) else column) for column in hist.columns]
        hist["Ticker"] = ticker
        hist["Company"] = COMPANIES.get(ticker, {}).get("company", ticker)
        frames.append(hist)

    if not frames:
        raise ValueError("Provide at least one ticker symbol.")
    daily = pd.concat(frames, ignore_index=True)
    for column in PRICE_COLUMNS:
        if column not in daily:
            daily[column] = daily["Close"] if column == "Adj Close" else pd.NA
    daily["Date"] = pd.to_datetime(daily["Date"], utc=True).dt.tz_convert(None).dt.normalize()
    daily = daily.dropna(subset=["Close"]).sort_values(["Ticker", "Date"])
    return daily


def add_daily_metrics(daily: pd.DataFrame) -> pd.DataFrame:
    """Add daily return, moving averages, and peak-to-date drawdown."""
    result = daily.copy().sort_values(["Ticker", "Date"])
    grouped = result.groupby("Ticker", sort=False)
    # Returns and drawdowns remain decimal fractions so Power BI percentage
    # formatting (e.g. 0.05 -> 5%) displays them correctly.
    result["Daily Return %"] = grouped["Adj Close"].pct_change(fill_method=None)
    result["MA20"] = grouped["Adj Close"].transform(lambda values: values.rolling(20, min_periods=20).mean())
    result["MA200"] = grouped["Adj Close"].transform(lambda values: values.rolling(200, min_periods=200).mean())
    rolling_peak = grouped["Adj Close"].cummax()
    result["Drawdown %"] = result["Adj Close"] / rolling_peak - 1
    result["Year"] = result["Date"].dt.year
    result["Month"] = result["Date"].dt.month
    result["YearMonth"] = result["Date"].dt.strftime("%Y-%m")
    return result


def resample_prices(daily: pd.DataFrame, frequency: str) -> pd.DataFrame:
    """Resample daily OHLCV per ticker, e.g. W-FRI or ME."""
    required = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    pieces: list[pd.DataFrame] = []
    for ticker, group in daily.groupby("Ticker", sort=True):
        indexed = group.sort_values("Date").set_index("Date")
        sampled = indexed[required].resample(frequency).agg(
            {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Adj Close": "last", "Volume": "sum"}
        ).dropna(subset=["Close"])
        sampled["Ticker"] = ticker
        sampled["Company"] = group["Company"].iloc[0]
        sampled["Daily Return %"] = sampled["Adj Close"].pct_change(fill_method=None)
        sampled["Year"] = sampled.index.year
        sampled["Month"] = sampled.index.month
        sampled["YearMonth"] = sampled.index.strftime("%Y-%m")
        pieces.append(sampled.reset_index())
    return pd.concat(pieces, ignore_index=True)


def make_company_dimension(tickers: Iterable[str]) -> pd.DataFrame:
    rows = []
    for ticker in sorted({item.strip().upper() for item in tickers if item.strip()}):
        details = COMPANIES.get(ticker, {"company": ticker, "exchange": "Unknown", "currency": "USD"})
        rows.append({"Ticker": ticker, **details})
    return pd.DataFrame(rows)


def make_date_dimension(daily: pd.DataFrame) -> pd.DataFrame:
    dates = pd.date_range(daily["Date"].min(), daily["Date"].max(), freq="D")
    frame = pd.DataFrame({"Date": dates})
    frame["Year"] = frame["Date"].dt.year
    frame["Quarter"] = "Q" + frame["Date"].dt.quarter.astype(str)
    frame["Month Number"] = frame["Date"].dt.month
    frame["Month"] = frame["Date"].dt.strftime("%B")
    frame["YearMonth"] = frame["Date"].dt.strftime("%Y-%m")
    frame["Week Start"] = frame["Date"] - pd.to_timedelta(frame["Date"].dt.weekday, unit="D")
    frame["Day Name"] = frame["Date"].dt.strftime("%A")
    frame["Is Trading Day"] = frame["Date"].isin(daily["Date"].unique())
    return frame


def prepare_exports(
    tickers: Iterable[str] = DEFAULT_TICKERS,
    start: str = "2021-01-01",
    end: str | None = None,
    output_dir: str | Path = "data/processed",
) -> dict[str, pd.DataFrame]:
    """Create refreshable daily, weekly, monthly, date, and company CSVs."""
    tickers = [ticker.strip().upper() for ticker in tickers if ticker.strip()]
    daily = add_daily_metrics(download_prices(tickers, start, end))
    weekly = resample_prices(daily, "W-FRI")
    monthly = resample_prices(daily, "ME")
    tables = {
        "stock_prices_daily": daily,
        "stock_prices_weekly": weekly,
        "stock_prices_monthly": monthly,
        "dim_company": make_company_dimension(tickers),
        "dim_date": make_date_dimension(daily),
    }
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    for table_name, frame in tables.items():
        frame.to_csv(folder / f"{table_name}.csv", index=False, date_format="%Y-%m-%d")
    return tables


if __name__ == "__main__":
    datasets = prepare_exports()
    print("Export complete")
    for name, frame in datasets.items():
        print(f"  {name}: {len(frame):,} rows")
