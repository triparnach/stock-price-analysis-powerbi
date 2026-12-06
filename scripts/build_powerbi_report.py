"""Create the PBIR page visuals for the included Power BI project."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "PowerBI" / "StockPriceAnalysis.Report"
PAGES = REPORT / "definition" / "pages"
VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json"


def stable_id(label: str) -> str:
    return hashlib.sha1(label.encode("utf-8")).hexdigest()[:20]


def column(table: str, name: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def measure(table: str, name: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def projection(field: dict, table: str, name: str, *, active: bool = False) -> dict:
    value = {
        "field": field,
        "queryRef": f"{table}.{name}",
        "nativeQueryRef": name,
    }
    if active:
        value["active"] = True
    return value


def visual(page_id: str, key: str, kind: str, pos: tuple[int, int, int, int, int], roles: dict) -> str:
    visual_id = stable_id(f"stock-price-analysis/{key}")
    query_state = {}
    for role, refs in roles.items():
        query_state[role] = {"projections": refs}
    doc = {
        "$schema": VISUAL_SCHEMA,
        "name": visual_id,
        "position": {
            "x": pos[0], "y": pos[1], "z": pos[2],
            "width": pos[3], "height": pos[4], "tabOrder": pos[2],
        },
        "visual": {
            "visualType": kind,
            "query": {"queryState": query_state},
            "drillFilterOtherVisuals": True,
        },
    }
    visual_dir = PAGES / page_id / "visuals" / visual_id
    visual_dir.mkdir(parents=True, exist_ok=True)
    (visual_dir / "visual.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    return visual_id


def slicer(page_id: str, key: str, table: str, field_name: str, pos: tuple[int, int, int, int, int]) -> str:
    return visual(page_id, key, "slicer", pos, {"Values": [projection(column(table, field_name), table, field_name, active=True)]})


def card(page_id: str, key: str, measure_name: str, pos: tuple[int, int, int, int, int]) -> str:
    table = "Stock Prices Daily"
    return visual(page_id, key, "cardVisual", pos, {"Data": [projection(measure(table, measure_name), table, measure_name)]})


def line(page_id: str, key: str, table: str, date_field: str, value_refs: list[tuple[str, str]], pos: tuple[int, int, int, int, int]) -> str:
    values = [projection(measure(owner, field), owner, field) for owner, field in value_refs]
    return visual(page_id, key, "lineChart", pos, {
        "Category": [projection(column("Date", "Date"), "Date", "Date", active=True)],
        "Y": values,
        "Series": [projection(column("Company", "Ticker"), "Company", "Ticker")],
    })


def bar(page_id: str, key: str, measure_table: str, measure_name: str, pos: tuple[int, int, int, int, int], category: str = "Ticker") -> str:
    return visual(page_id, key, "clusteredColumnChart", pos, {
        "Category": [projection(column("Company", category), "Company", category, active=True)],
        "Y": [projection(measure(measure_table, measure_name), measure_table, measure_name)],
    })


def make_page(page_id: str, display_name: str, page_order: list[str]) -> None:
    page_dir = PAGES / page_id
    (page_dir / "visuals").mkdir(parents=True, exist_ok=True)
    page_doc = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": page_id,
        "displayName": display_name,
        "displayOption": "FitToPage",
        "height": 720,
        "width": 1280,
    }
    (page_dir / "page.json").write_text(json.dumps(page_doc, indent=2) + "\n", encoding="utf-8")
    page_order.append(page_id)


def main() -> None:
    first_page = "382c2c2e563642ccbb0f"
    second_page = stable_id("stock-price-analysis/returns-frequency-page")
    page_order: list[str] = []
    make_page(first_page, "Market Overview", page_order)
    make_page(second_page, "Returns & Frequency", page_order)

    # Overview: company/date slicers, KPI cards, adjusted price and volume.
    slicer(first_page, "overview-company-slicer", "Company", "Ticker", (20, 18, 1000, 185, 82))
    slicer(first_page, "overview-date-slicer", "Date", "Date", (220, 18, 2000, 280, 185))
    card(first_page, "overview-latest-close", "Latest Close", (520, 18, 3000, 225, 82))
    card(first_page, "overview-volatility", "Annualized Volatility %", (760, 18, 4000, 225, 82))
    card(first_page, "overview-total-volume", "Total Volume", (1000, 18, 5000, 260, 82))
    line(first_page, "overview-adjusted-close", "Stock Prices Daily", "Date", [
        ("Stock Prices Daily", "Average Close"),
        ("Stock Prices Daily", "20-Day Moving Average"),
        ("Stock Prices Daily", "200-Day Moving Average"),
    ], (20, 120, 6000, 820, 560))
    bar(first_page, "overview-company-volume", "Stock Prices Daily", "Total Volume", (860, 120, 7000, 400, 270))
    line(first_page, "overview-weekly-context", "Stock Prices Weekly", "Date", [
        ("Stock Prices Weekly", "Weekly Close"),
    ], (860, 405, 8000, 400, 275))

    # Second page: repeat slicers so each page remains independently interactive.
    slicer(second_page, "frequency-company-slicer", "Company", "Ticker", (20, 18, 1000, 190, 82))
    slicer(second_page, "frequency-date-slicer", "Date", "Date", (225, 18, 2000, 350, 82))
    line(second_page, "frequency-weekly-close", "Stock Prices Weekly", "Date", [
        ("Stock Prices Weekly", "Weekly Close"),
    ], (20, 120, 3000, 610, 270))
    line(second_page, "frequency-monthly-close", "Stock Prices Monthly", "Date", [
        ("Stock Prices Monthly", "Monthly Close"),
    ], (650, 120, 4000, 610, 270))
    bar(second_page, "frequency-weekly-volume", "Stock Prices Weekly", "Weekly Volume", (20, 410, 5000, 610, 285))
    bar(second_page, "frequency-monthly-volume", "Stock Prices Monthly", "Monthly Volume", (650, 410, 6000, 610, 285))

    pages_doc = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": page_order,
        "activePageName": first_page,
    }
    (PAGES / "pages.json").write_text(json.dumps(pages_doc, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
