"""Refresh the Power BI-ready CSVs from Yahoo Finance."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.stock_analysis import DEFAULT_TICKERS, prepare_exports


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tickers", nargs="+", default=DEFAULT_TICKERS, help="Symbols, e.g. AAPL MSFT NVDA")
    parser.add_argument("--start", default="2021-01-01", help="First date to include (YYYY-MM-DD)")
    parser.add_argument("--end", default=None, help="End date, exclusive; defaults to the latest available quote")
    args = parser.parse_args()

    tables = prepare_exports(args.tickers, args.start, args.end)
    print("Updated data/processed:")
    for name, frame in tables.items():
        print(f"  {name}.csv — {len(frame):,} rows")


if __name__ == "__main__":
    main()
