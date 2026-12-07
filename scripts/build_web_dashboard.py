"""Build a recruiter-facing interactive web preview and README screenshot."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"


def read_records(filename: str) -> list[dict]:
    frame = pd.read_csv(DATA / filename)
    keep = ["Date", "Ticker", "Company", "Close", "Adj Close", "Volume"]
    if "MA20" in frame:
        keep.extend(["MA20", "MA200"])
    if "Daily Return %" in frame:
        keep.append("Daily Return %")
    frame = frame[keep].rename(
        columns={
            "Date": "date",
            "Ticker": "ticker",
            "Company": "company",
            "Close": "close",
            "Adj Close": "adjClose",
            "Volume": "volume",
            "MA20": "ma20",
            "MA200": "ma200",
            "Daily Return %": "returnPct",
        }
    )
    frame["date"] = pd.to_datetime(frame["date"]).dt.strftime("%Y-%m-%d")
    return json.loads(frame.to_json(orient="records", double_precision=5))


def write_dashboard() -> None:
    payload = {
        "daily": read_records("stock_prices_daily.csv"),
        "weekly": read_records("stock_prices_weekly.csv"),
        "monthly": read_records("stock_prices_monthly.csv"),
    }
    embedded = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    latest = max(record["date"] for record in payload["daily"])
    html = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Interactive stock price analysis dashboard for Apple and Microsoft, built with Pandas and Power BI.">
  <title>Stock Price Analysis | Triparna Chatterjee</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root{color-scheme:light;--canvas:#f3f4f6;--surface:#fff;--surface-soft:#f8f9fb;--ink:#171a21;--muted:#707784;--line:#e6e8ec;--nav:#141923;--nav-muted:#9aa2af;--blue:#4d68d7;--teal:#178c79;--purple:#7354bd;--shadow:0 12px 32px rgba(25,31,44,.055)}
    *{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:28px}body{margin:0;background:var(--canvas);color:var(--ink);font-family:'DM Sans',sans-serif;min-height:100vh;-webkit-font-smoothing:antialiased}
    h1,h2,h3,p{margin:0}.app{min-height:100vh;display:grid;grid-template-columns:248px minmax(0,1fr)}.sidebar{position:sticky;top:0;height:100vh;display:flex;flex-direction:column;padding:27px 18px 20px;background:var(--nav);color:#f6f7f9}.side-brand{display:flex;align-items:center;gap:12px;padding:2px 8px 27px;color:inherit;text-decoration:none}.side-mark{width:42px;height:42px;display:grid;place-items:center;border-radius:13px;background:#f5f5f3;color:#141923;font:800 14px Manrope;letter-spacing:-.6px}.side-brand strong{display:block;font:700 13px Manrope;letter-spacing:-.15px}.side-brand small{display:block;margin-top:4px;color:#a1a8b3;font-size:10px}.side-kicker{padding:0 12px 10px;color:#758090;font-size:9px;font-weight:700;letter-spacing:1.35px}.side-nav{display:grid;gap:5px}.nav-link{display:flex;align-items:center;gap:12px;min-height:44px;padding:0 12px;border-radius:11px;color:#aeb6c2;text-decoration:none;font-size:12px;font-weight:600;transition:background .18s,color .18s}.nav-link:hover{background:#202632;color:#fff}.nav-link.active{background:#252c39;color:#fff;box-shadow:inset 2px 0 #a5b6ff}.nav-icon{width:18px;height:18px;display:grid;place-items:center;color:currentColor;flex:none}.nav-icon svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.side-bottom{margin-top:auto;padding:16px 12px 2px;border-top:1px solid #2a303b}.side-bottom>span{display:block;color:#758090;font-size:9px;font-weight:700;letter-spacing:1.2px}.side-bottom strong{display:block;margin-top:9px;font-size:12px}.side-bottom small{display:block;margin-top:4px;color:#9ca5b2;font-size:10px}.powerbi-link{display:flex;align-items:center;justify-content:center;margin-top:16px;padding:10px 11px;border:1px solid #414957;border-radius:10px;color:#f1f2f4;text-decoration:none;font-size:11px;font-weight:600;transition:background .18s,border-color .18s}.powerbi-link:hover{background:#252c39;border-color:#697384}
    .main{min-width:0}.main-inner{width:min(100%,1570px);margin:0 auto;padding:26px clamp(20px,3vw,48px) 28px}.top{display:flex;align-items:center;justify-content:space-between;gap:18px;margin-bottom:28px}.crumb{font-size:11px;font-weight:600;color:#545c69}.crumb span{margin:0 7px;color:#b0b5bd}.top-right{display:flex;align-items:center;gap:12px}.live{display:inline-flex;align-items:center;gap:8px;padding:8px 12px;border:1px solid #dce9e4;border-radius:99px;background:#f4fbf7;color:#22755c;font-size:10px;font-weight:700;letter-spacing:.1px}.live:before{content:'';width:7px;height:7px;border-radius:50%;background:#45aa83;box-shadow:0 0 0 3px #45aa831c}.avatar{width:34px;height:34px;display:grid;place-items:center;border:1px solid #e1e4e8;border-radius:50%;background:#fff;color:#343a45;font:700 11px Manrope}
    .hero{display:flex;justify-content:space-between;align-items:center;gap:24px;margin:0 0 18px;padding:5px 1px 18px}.eyebrow{font-size:9px;letter-spacing:1.5px;text-transform:uppercase;color:#77808d;font-weight:700;margin-bottom:9px}.hero h2{font:800 clamp(25px,2.7vw,34px) Manrope;letter-spacing:-1.1px;color:#181b22}.hero p{color:#6d7480;margin-top:7px;font-size:12px}.hero-tags{display:flex;align-items:center;gap:8px}.hero-tag{display:flex;align-items:center;gap:9px;min-width:118px;padding:9px 12px;border:1px solid var(--line);border-radius:11px;background:var(--surface);box-shadow:0 2px 8px rgba(20,25,35,.025)}.hero-tag i{display:block;width:8px;height:8px;border-radius:50%;background:var(--tag-color);box-shadow:0 0 0 4px color-mix(in srgb,var(--tag-color) 14%,white)}.hero-tag strong{font-size:11px;color:#252a33}.hero-tag small{margin-left:auto;color:#838a95;font-size:9px}
    .filters{display:flex;align-items:end;gap:10px;flex-wrap:wrap;margin-bottom:14px;padding:13px 14px;border:1px solid var(--line);border-radius:15px;background:var(--surface);box-shadow:var(--shadow)}.field{display:flex;flex-direction:column;gap:6px;min-width:120px}.field label{font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:.8px;color:#7c8490}select,input{height:37px;min-width:0;padding:0 11px;border:1px solid #e3e6ea;border-radius:9px;background:#fff;color:#29303a;font:500 11px 'DM Sans';outline:none;color-scheme:light;transition:border-color .16s,box-shadow .16s}select:hover,input:hover{border-color:#c6ccd4}select:focus,input:focus{border-color:#8798e8;box-shadow:0 0 0 3px #627bd51c}.date-field{min-width:136px}.date-field input{width:100%}
    .kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px;margin-bottom:14px}.kpi,.panel{background:var(--surface);border:1px solid var(--line);border-radius:15px;box-shadow:var(--shadow)}.kpi{position:relative;overflow:hidden;min-height:108px;padding:15px 16px}.kpi:before{content:'';position:absolute;left:0;top:17px;bottom:17px;width:3px;border-radius:0 4px 4px 0;background:var(--accent,#4d68d7)}.kpi:nth-child(2){--accent:#178c79}.kpi:nth-child(3){--accent:#cf9840}.kpi:nth-child(4){--accent:#7354bd}.kpi-label{color:#757d89;font-size:10px;font-weight:600;position:relative;z-index:1}.kpi-value{font:800 clamp(19px,1.8vw,24px) Manrope;margin-top:10px;letter-spacing:-.6px;position:relative;z-index:1;color:#20242c;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kpi:first-child .kpi-value{font-size:clamp(16px,1.45vw,20px);letter-spacing:-.8px}.kpi-note{font-size:9px;color:#9299a3;margin-top:4px;position:relative;z-index:1}
    .grid{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(300px,1fr);gap:13px;margin-bottom:13px}.panel{padding:16px 17px;min-width:0;scroll-margin-top:20px}.panel-head{display:flex;align-items:start;justify-content:space-between;gap:16px;margin-bottom:8px}.panel h3{font:700 13px Manrope;letter-spacing:-.12px;color:#252a33}.panel-head p{font-size:10px;color:#858c97;margin-top:5px}.legend-note{color:#959ba5;font-size:9px;white-space:nowrap;padding-top:2px}.chart{width:100%;height:340px}.chart.short{height:285px}.footer{display:flex;justify-content:space-between;gap:20px;color:#858c97;font-size:9px;margin-top:15px;padding:2px 3px}.footer a{color:#5369c9;text-decoration:none;font-weight:700}.footer a:hover{color:#344aa7;text-decoration:underline}.error{display:none;margin:14px 0;padding:14px;border:1px solid #f1d9bd;border-radius:12px;color:#865414;background:#fff9f0}
    .js-plotly-plot .modebar{opacity:.28;transition:opacity .18s}.panel:hover .js-plotly-plot .modebar{opacity:.85}
    @media(max-width:1120px){.app{grid-template-columns:214px minmax(0,1fr)}.sidebar{padding-left:14px;padding-right:14px}.main-inner{padding-left:22px;padding-right:22px}.grid{grid-template-columns:minmax(0,1.35fr) minmax(270px,1fr)}}
    @media(max-width:900px){.app{grid-template-columns:1fr}.sidebar{position:sticky;z-index:20;height:auto;min-height:66px;flex-direction:row;align-items:center;gap:16px;padding:10px 18px;border-bottom:1px solid #303642}.side-brand{padding:0;flex:none}.side-mark{width:38px;height:38px}.side-brand small,.side-kicker,.side-bottom{display:none}.side-nav{display:flex;flex:1;gap:4px;overflow-x:auto}.nav-link{min-height:40px;padding:0 11px;white-space:nowrap}.main-inner{padding-top:20px}.grid{grid-template-columns:1fr}.chart{height:315px}.hero{padding-bottom:14px}}
    @media(max-width:620px){.sidebar{gap:8px;padding:9px 11px}.side-brand{gap:8px}.side-mark{width:34px;height:34px;border-radius:11px}.side-brand strong{font-size:11px}.nav-link{gap:0;padding:0 10px;font-size:10px}.nav-icon{display:none}.main-inner{padding:15px 12px 22px}.top{margin-bottom:21px}.crumb{font-size:10px}.top-right{gap:7px}.live{padding:7px 9px;font-size:9px}.avatar{width:30px;height:30px}.hero{align-items:start;flex-direction:column;gap:14px;margin-bottom:12px}.hero h2{font-size:26px}.hero-tags{flex-wrap:wrap}.filters{gap:8px;padding:11px}.field{flex:1;min-width:calc(50% - 8px)}.date-field{min-width:calc(50% - 8px)}.kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.kpi{min-height:96px;padding:13px 12px}.kpi-value{font-size:18px}.kpi-note{font-size:8px}.panel{padding:14px 10px}.panel-head{gap:8px}.panel h3{font-size:12px}.panel-head p{font-size:9px}.legend-note{display:none}.chart{height:285px}.chart.short{height:265px}.footer{flex-direction:column;gap:6px}}
    /* Fernly visual system adapted for the stock analysis workspace. */
    :root{color-scheme:light;--canvas:#e9ebe9;--surface:#fdfdfc;--surface-soft:#f5f6f5;--ink:#131a15;--muted:#646d67;--line:#e3e7e4;--nav:#f5f6f5;--nav-muted:#646d67;--green:#1d7347;--green-dark:#125c37;--blue:#6e9cc4;--shadow:0 8px 24px rgba(19,36,25,.045)}
    html,body{min-height:100%;background:var(--canvas);font-family:'Plus Jakarta Sans',sans-serif;color:var(--ink)}
    .app{min-height:100vh;grid-template-columns:232px minmax(0,1fr);gap:14px;padding:12px;background:var(--canvas)}
    .sidebar{position:sticky;top:12px;height:calc(100vh - 24px);padding:20px 14px 16px;background:var(--surface-soft);color:var(--ink);border:1px solid var(--line);border-radius:25px}
    .side-brand{padding:2px 8px 25px}.side-mark{border-radius:14px;background:var(--green);color:#fff;font:800 13px 'Plus Jakarta Sans';box-shadow:0 7px 16px rgba(29,115,71,.18)}.side-brand strong{font:700 12px 'Plus Jakarta Sans'}.side-brand small{color:var(--muted)}.side-kicker{color:#89928c;font-size:9px;letter-spacing:1.15px}
    .side-nav{gap:6px}.nav-link{position:relative;min-height:43px;border-radius:13px;color:#647069;font:600 11px 'Plus Jakarta Sans';transition:background .16s,color .16s}.nav-link:hover{background:#e9ede9;color:var(--ink)}.nav-link.active{background:#e9ede9;color:var(--green-dark);box-shadow:none}.nav-link.active:before{content:'';position:absolute;left:0;top:10px;bottom:10px;width:4px;border-radius:0 5px 5px 0;background:var(--green)}
    .side-bottom{border:0;border-radius:18px;background:linear-gradient(145deg,#1d7347,#125c37);padding:15px 13px;color:#fff;box-shadow:0 10px 20px rgba(29,115,71,.12)}.side-bottom>span,.side-bottom small{color:#c4ddce}.side-bottom strong{font-size:12px}.powerbi-link{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.24);color:#fff;border-radius:11px}.powerbi-link:hover{background:rgba(255,255,255,.2);border-color:rgba(255,255,255,.42)}
    .main{min-width:0}.main-inner{width:min(100%,1600px);min-height:calc(100vh - 24px);padding:12px clamp(14px,2vw,26px) 18px;background:var(--surface-soft);border:1px solid var(--line);border-radius:25px}
    .top{min-height:54px;margin-bottom:18px;padding:8px 10px 8px 15px;border:1px solid var(--line);border-radius:19px;background:#eef0ee}.crumb{color:#68726b;font-size:10px}.top-right{gap:9px}.top-search{display:flex;align-items:center;gap:8px;width:min(290px,31vw);height:36px;padding:0 12px;border:1px solid #e5e8e5;border-radius:999px;background:var(--surface);color:#8a938d}.top-search svg{width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:2}.top-search input{width:100%;height:30px;padding:0;border:0;background:transparent;font:500 10px 'Plus Jakarta Sans';box-shadow:none}.top-search input:focus{border:0;box-shadow:none}.icon-button{width:35px;height:35px;display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;background:var(--surface);color:#59645c;cursor:pointer}.icon-button:hover{border-color:#c9d6cd;color:var(--green)}.icon-button svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.live{border:1px solid #d9e9df;background:#edf6f0;color:var(--green-dark);font-size:9px}.live:before{background:#4a9b6c;box-shadow:0 0 0 3px #4a9b6c1c}.avatar{border-color:#e3e7e4;background:var(--surface);color:var(--green-dark);font:700 10px 'Plus Jakarta Sans'}
    .hero{padding:5px 2px 17px}.eyebrow{color:var(--green);letter-spacing:1.25px}.hero h2{font:800 clamp(25px,2.7vw,34px) 'Plus Jakarta Sans';letter-spacing:-1.1px;color:var(--ink)}.hero p{color:var(--muted);font-size:11px}.hero-tag{border-color:var(--line);border-radius:12px;background:var(--surface);box-shadow:0 3px 10px rgba(18,50,29,.025)}.hero-tag i{box-shadow:0 0 0 4px rgba(29,115,71,.11)}.hero-tag strong{font:700 10px 'Plus Jakarta Sans';color:var(--ink)}.hero-tag small{font-size:8px;color:var(--muted)}
    .filters{gap:9px;margin-bottom:12px;padding:12px;border:1px solid var(--line);border-radius:18px;background:var(--surface);box-shadow:0 5px 16px rgba(19,36,25,.035)}.field label{color:#78827b;font-size:8px;letter-spacing:.7px}.field select,.field input{border-color:#e3e7e4;border-radius:10px;background:var(--surface);color:var(--ink);font:500 10px 'Plus Jakarta Sans';color-scheme:light}.field select:focus,.field input:focus{border-color:#7fb08f;box-shadow:0 0 0 3px rgba(29,115,71,.12)}
    .kpis{gap:10px;margin-bottom:12px}.kpi,.panel{border:1px solid var(--line);border-radius:19px;background:var(--surface);box-shadow:0 5px 18px rgba(19,36,25,.035)}.kpi{min-height:126px;padding:17px 16px}.kpi:before{display:none}.kpi-label{color:#717c74;font:600 9px 'Plus Jakarta Sans'}.kpi-value{font:800 clamp(21px,2vw,29px) 'Plus Jakarta Sans';letter-spacing:-1px;color:var(--ink)}.kpi:first-child{min-height:126px;background:radial-gradient(ellipse at 100% 0%,rgba(255,255,255,.16),transparent 55%),linear-gradient(135deg,#1d7347,#125c37);border-color:#1d7347;box-shadow:0 12px 24px rgba(29,115,71,.16)}.kpi:first-child .kpi-label,.kpi:first-child .kpi-note{color:#d8eadf}.kpi:first-child .kpi-value{color:#fff;font-size:clamp(22px,2.1vw,30px)}.kpi-note{color:#909991;font-size:8px}
    .grid{grid-template-columns:minmax(0,2fr) minmax(230px,1fr) minmax(220px,.95fr);gap:11px;margin-bottom:12px}.panel{padding:15px 15px}.panel h3{font:700 12px 'Plus Jakarta Sans';color:var(--ink)}.panel-head p{font:500 9px 'Plus Jakarta Sans';color:#7d8780}.chart{height:310px}.chart.short{height:255px}.coverage{display:flex;flex-direction:column;min-height:100%;gap:15px}.coverage-title{display:flex;justify-content:space-between;align-items:center}.coverage-badge{padding:5px 8px;border:1px solid #d9eadf;border-radius:99px;background:#edf6f0;color:var(--green-dark);font-size:8px;font-weight:700}.coverage-source{display:flex;align-items:center;gap:10px;padding:11px;border:1px solid var(--line);border-radius:13px;background:#fafbfa}.coverage-mark{width:31px;height:31px;display:grid;place-items:center;border-radius:10px;background:#e8f2eb;color:var(--green);font:800 13px 'Plus Jakarta Sans'}.coverage-source strong,.coverage-source small{display:block}.coverage-source strong{font-size:9px}.coverage-source small{margin-top:3px;color:#7d8780;font-size:8px}.coverage-range{margin-top:auto}.coverage-range small{color:#7d8780;font-size:8px}.coverage-range strong{display:block;margin-top:6px;font-size:12px}.coverage-rule{height:1px;background:var(--line)}.coverage-count{display:flex;justify-content:space-between;color:#69746c;font-size:8px}.coverage-count strong{color:var(--ink)}.coverage-link{margin-top:auto;display:flex;justify-content:center;align-items:center;padding:10px;border:0;border-radius:12px;background:var(--green);color:#fff;text-decoration:none;font-size:9px;font-weight:700;transition:background .15s}.coverage-link:hover{background:var(--green-dark)}
    .panel#performance{margin-bottom:12px}.footer{color:#78827b;font:500 8px 'Plus Jakarta Sans'}.footer a{color:var(--green)}.error{border-color:#f0d8b9;border-radius:14px;background:#fff8ee}
    html[data-theme="dark"]{color-scheme:dark;--canvas:#0a0e0b;--surface:#172019;--surface-soft:#111712;--ink:#e7eee9;--muted:#9ba69f;--line:#243029;--nav:#111712;--nav-muted:#9ba69f;--shadow:0 8px 26px rgba(0,0,0,.22)}html[data-theme="dark"] .sidebar,html[data-theme="dark"] .main-inner{background:var(--surface-soft);border-color:var(--line)}html[data-theme="dark"] .top{background:#141b16;border-color:var(--line)}html[data-theme="dark"] .top-search,html[data-theme="dark"] .icon-button,html[data-theme="dark"] .avatar,html[data-theme="dark"] .filters,html[data-theme="dark"] .field select,html[data-theme="dark"] .field input,html[data-theme="dark"] .hero-tag{background:var(--surface);border-color:var(--line);color:var(--ink)}html[data-theme="dark"] .hero h2,html[data-theme="dark"] .hero-tag strong,html[data-theme="dark"] .panel h3,html[data-theme="dark"] .coverage-range strong,html[data-theme="dark"] .coverage-count strong{color:var(--ink)}html[data-theme="dark"] .nav-link{color:#aab4ad}html[data-theme="dark"] .nav-link:hover,html[data-theme="dark"] .nav-link.active{background:#1c2820;color:#bce0c8}html[data-theme="dark"] .coverage-source{background:#141b16;border-color:var(--line)}html[data-theme="dark"] .coverage-mark{background:#1d3425}html[data-theme="dark"] .live,html[data-theme="dark"] .coverage-badge{background:#1c3022;border-color:#294835;color:#bce0c8}html[data-theme="dark"] .kpi:first-child{background:radial-gradient(ellipse at 100% 0%,rgba(255,255,255,.12),transparent 55%),linear-gradient(135deg,#1d7347,#125c37)}
    @media(max-width:1120px){.grid{grid-template-columns:minmax(0,1.5fr) minmax(250px,1fr)}.coverage{grid-column:span 2;min-height:250px}.coverage-range{margin-top:0}}
    @media(max-width:900px){.app{grid-template-columns:1fr;gap:8px;padding:8px}.sidebar{position:sticky;top:8px;height:auto;min-height:64px;flex-direction:row;align-items:center;gap:12px;padding:9px 12px;border-radius:20px;border:1px solid var(--line);background:var(--surface-soft);color:var(--ink)}.side-brand{padding:0;flex:none}.side-brand small,.side-kicker,.side-bottom{display:none}.side-nav{display:flex;flex:1;gap:4px;overflow:auto}.nav-link{min-height:40px;padding:0 10px}.main-inner{min-height:calc(100vh - 80px);padding:10px 16px 16px}.grid{grid-template-columns:minmax(0,1.5fr) minmax(250px,1fr)}.coverage{grid-column:span 2}.chart{height:300px}}
    @media(max-width:620px){.app{gap:7px;padding:7px}.sidebar{gap:7px;padding:8px 9px;border-radius:17px}.side-brand{gap:7px}.side-mark{width:34px;height:34px}.side-brand strong{font-size:10px}.nav-link{min-height:36px;padding:0 8px;font-size:9px}.nav-icon{display:none}.main-inner{min-height:calc(100vh - 69px);padding:9px 10px 14px;border-radius:19px}.top{min-height:45px;margin-bottom:13px;padding:5px 7px 5px 10px;border-radius:15px}.crumb{font-size:8px}.top-right{gap:5px}.top-search{width:36px;height:33px;padding:0 9px;border:0;background:transparent}.top-search input{display:none}.icon-button{width:31px;height:31px}.live{padding:6px 7px;font-size:7px}.avatar{width:28px;height:28px}.hero{align-items:start;flex-direction:column;gap:12px;margin-bottom:8px;padding-bottom:11px}.hero h2{font-size:23px}.hero p{font-size:9px}.hero-tags{flex-wrap:wrap}.filters{gap:7px;padding:9px;border-radius:15px}.field{flex:1;min-width:calc(50% - 7px)}.date-field{min-width:calc(50% - 7px)}.kpis{grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}.kpi,.kpi:first-child{min-height:94px;padding:12px 11px;border-radius:15px}.kpi-value,.kpi:first-child .kpi-value{font-size:18px}.kpi-note{font-size:7px}.grid{grid-template-columns:1fr;gap:8px}.coverage{grid-column:auto;min-height:250px}.panel{padding:12px 10px;border-radius:16px}.panel-head{gap:8px}.panel h3{font-size:11px}.panel-head p{font-size:8px}.legend-note{display:none}.chart{height:260px}.chart.short{height:235px}.footer{flex-direction:column;gap:6px}}
  </style>
</head>
<body><div class="app">
  <aside class="sidebar" aria-label="Dashboard navigation">
    <a class="side-brand" href="#overview" aria-label="Triparna Chatterjee market dashboard"><span class="side-mark">TC</span><span><strong>Triparna Chatterjee</strong><small>Market analysis</small></span></a>
    <div class="side-kicker">WORKSPACE</div>
    <nav class="side-nav" aria-label="Dashboard sections">
      <a class="nav-link active" href="#overview"><span class="nav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/></svg></span>Overview</a>
      <a class="nav-link" href="#prices"><span class="nav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 17 6-6 4 4 8-9M15 6h6v6"/></svg></span>Price trends</a>
      <a class="nav-link" href="#volume"><span class="nav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 20V10M12 20V4M19 20v-7"/></svg></span>Trading volume</a>
      <a class="nav-link" href="#performance"><span class="nav-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h4l3-8 4 16 3-8h4"/></svg></span>Performance</a>
    </nav>
    <div class="side-bottom"><span>MARKET DATA</span><strong>Yahoo Finance</strong><small>Historical prices · USD</small><a class="powerbi-link" href="https://github.com/triparnach/stock-price-analysis-powerbi/blob/main/PowerBI/StockPriceAnalysis.pbix">Power BI Desktop report ↗</a></div>
  </aside>
  <main class="main"><div class="main-inner">
  <header class="top"><div class="crumb">Market analysis <span>/</span> Overview</div><div class="top-right"><label class="top-search" aria-label="Search companies"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg><input id="marketSearch" list="companyOptions" placeholder="Search companies" autocomplete="off"><datalist id="companyOptions"><option value="Apple (AAPL)"><option value="Microsoft (MSFT)"></datalist></label><span class="live">Data through __UPDATED__</span><button class="icon-button" id="themeToggle" type="button" aria-label="Switch to dark theme" title="Toggle theme"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.2 15.2A8.4 8.4 0 0 1 8.8 3.8 8.6 8.6 0 1 0 20.2 15.2Z"/></svg></button><span class="avatar" aria-label="Triparna Chatterjee">TC</span></div></header>
  <section class="hero" id="overview"><div><div class="eyebrow">EQUITY MARKETS</div><h2>Market overview</h2><p>Price trends and trading activity for Apple and Microsoft.</p></div><div class="hero-tags"><span class="hero-tag"><i style="--tag-color:#1d7347"></i><strong>AAPL</strong><small>Apple</small></span><span class="hero-tag"><i style="--tag-color:#6e9cc4"></i><strong>MSFT</strong><small>Microsoft</small></span></div></section>
  <section class="filters" aria-label="Dashboard filters"><div class="field"><label for="ticker">Company</label><select id="ticker"><option value="ALL">Both companies</option><option value="AAPL">Apple (AAPL)</option><option value="MSFT">Microsoft (MSFT)</option></select></div><div class="field"><label for="frequency">Frequency</label><select id="frequency"><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></div><div class="field"><label for="metric">Price field</label><select id="metric"><option value="close" selected>Close</option><option value="adjClose">Adjusted close</option></select></div><div class="field date-field"><label for="from">From</label><input type="date" id="from"></div><div class="field date-field"><label for="to">To</label><input type="date" id="to"></div></section>
  <section class="kpis"><article class="kpi"><div class="kpi-label" id="latestLabel">Latest close</div><div class="kpi-value" id="latest">—</div><div class="kpi-note" id="latestNote">Selected company</div></article><article class="kpi"><div class="kpi-label" id="returnLabel">Period return</div><div class="kpi-value" id="return">—</div><div class="kpi-note">From first selected date</div></article><article class="kpi"><div class="kpi-label">Trading volume</div><div class="kpi-value" id="volume">—</div><div class="kpi-note">Shares in selected period</div></article><article class="kpi"><div class="kpi-label">Trading sessions</div><div class="kpi-value" id="sessions">—</div><div class="kpi-note" id="sessionsNote">Selected companies</div></article></section>
  <div id="plotly-error" class="error">Charts need an internet connection to load Plotly. The data and Power BI project are available in the GitHub repository.</div>
  <section class="grid"><article class="panel" id="prices"><div class="panel-head"><div><h3>Price trend</h3><p id="priceSubtitle">Daily close · 20 and 200 trading-day averages</p></div><span class="legend-note">Drag to zoom</span></div><div id="priceChart" class="chart"></div></article><article class="panel" id="volume"><div class="panel-head"><div><h3>Trading volume</h3><p>Weekly shares traded</p></div><span class="legend-note">Weekly totals</span></div><div id="volumeChart" class="chart"></div></article><article class="panel coverage"><div class="coverage-title"><div><h3>Data coverage</h3><p style="margin-top:5px;font-size:9px;color:#7d8780">Source and selected period</p></div><span class="coverage-badge">HISTORICAL</span></div><div class="coverage-source"><span class="coverage-mark">Y</span><span><strong>Yahoo Finance</strong><small>Daily · weekly · monthly</small></span></div><div class="coverage-range"><small>Available date range</small><strong id="coverageRange">—</strong></div><div class="coverage-rule"></div><div class="coverage-count"><span>AAPL records</span><strong id="aaplRows">—</strong></div><div class="coverage-count"><span>MSFT records</span><strong id="msftRows">—</strong></div><a class="coverage-link" href="https://github.com/triparnach/stock-price-analysis-powerbi/blob/main/PowerBI/StockPriceAnalysis.pbix">Open Power BI report ↗</a></article></section>
  <section class="panel" id="performance"><div class="panel-head"><div><h3>Relative performance</h3><p>Indexed to $100 at the start of the selected period</p></div></div><div id="frequencyChart" class="chart short"></div></section>
  <footer class="footer"><span>Yahoo Finance · Historical market data</span><span><a href="https://github.com/triparnach/stock-price-analysis-powerbi">GitHub project ↗</a> · <a href="https://github.com/triparnach/stock-price-analysis-powerbi/blob/main/PowerBI/StockPriceAnalysis.pbix">Power BI report ↗</a></span></footer>
  </div></main>
</div>
<script>
const MARKET_DATA = __DATA__;
const COLORS={AAPL:'#1d7347',MSFT:'#6e9cc4'};
const $=id=>document.getElementById(id);
const dates=MARKET_DATA.daily.map(r=>r.date).sort();
const symbols=['AAPL','MSFT'];
const fmtMoney=v=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(v);
const fmtNum=v=>new Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:1}).format(v);
const fmtPct=v=>(v>=0?'+':'')+(v*100).toFixed(2)+'%';
const plotCfg={responsive:true,displaylogo:false,modeBarButtonsToRemove:['lasso2d','select2d']};
function themeColors(){const dark=document.documentElement.dataset.theme==='dark';return dark?{ink:'#c8d2cb',grid:'#26332a',axis:'#354239',legend:'#c8d2cb',range:'#1b281f'}:{ink:'#646d67',grid:'#e7ebe7',axis:'#d9dfda',legend:'#59645c',range:'#edf2ee'}}
function themedLayout(){const t=themeColors();return {...baseLayout,font:{...baseLayout.font,family:'Plus Jakarta Sans, sans-serif',color:t.ink},legend:{...baseLayout.legend,font:{color:t.legend,size:9}},xaxis:{...baseLayout.xaxis,gridcolor:t.grid,linecolor:t.axis,tickfont:{size:9,color:t.ink}},yaxis:{...baseLayout.yaxis,gridcolor:t.grid,zerolinecolor:t.axis,tickfont:{size:9,color:t.ink}}}}
const baseLayout={paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{family:'Plus Jakarta Sans, sans-serif',color:'#646d67',size:10},margin:{l:58,r:18,t:10,b:48},legend:{orientation:'h',y:-.22,x:0,font:{color:'#59645c',size:9}},hovermode:'x unified',hoverlabel:{bgcolor:'#172019',bordercolor:'#172019',font:{color:'#fff'}},xaxis:{gridcolor:'#e7ebe7',linecolor:'#d9dfda',showline:true,tickfont:{size:9,color:'#646d67'}},yaxis:{gridcolor:'#e7ebe7',zerolinecolor:'#d9dfda',tickfont:{size:9,color:'#646d67'},tickformat:'$,.0f'}};
function selectedSymbols(){return $('ticker').value==='ALL'?symbols:[$('ticker').value]}
function inRange(r){return r.date>=$('from').value&&r.date<=$('to').value}
function setKpis(rows){
 const dayRows=MARKET_DATA.daily.filter(inRange), sel=selectedSymbols();
 const priceKey=$('metric').value;
 let latest=[],first=[],last=[],vol=0,count=0;
 for(const ticker of sel){const a=dayRows.filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));if(!a.length)continue;first.push(a[0]);last.push(a.at(-1));latest.push(a.at(-1));vol+=a.reduce((s,r)=>s+(r.volume||0),0);count+=a.length}
 $('latestLabel').textContent=priceKey==='close'?'Latest close':'Latest adjusted close';
 $('latest').textContent=latest.length===1?fmtMoney(latest[0][priceKey]):latest.length?latest.map(r=>fmtMoney(r[priceKey])).join(' / '):'—';
 $('latestNote').textContent=latest.length===1?latest[0].company+' · '+latest[0].date:latest.length?'AAPL / MSFT · '+latest[0].date:'No rows in range';
 const returns=first.map((r,i)=>(last[i][priceKey]/r[priceKey])-1);const avgReturn=returns.length?returns.reduce((s,x)=>s+x,0)/returns.length:null;
 $('returnLabel').textContent=returns.length>1?'Average selected return':'Period return';$('return').textContent=avgReturn===null?'—':fmtPct(avgReturn);$('volume').textContent=fmtNum(vol);$('sessions').textContent=count.toLocaleString();$('sessionsNote').textContent=sel.length===1?'Trading days for '+sel[0]:'Trading days across both companies';
}
function renderPrice(){
 const frequency=$('frequency').value,metric=$('metric').value,rows=MARKET_DATA[frequency].filter(inRange),traces=[];
 $('priceSubtitle').textContent=frequency==='daily'?'Daily close · 20 and 200 trading-day averages':frequency==='weekly'?'Friday-ending weekly close':'Month-end close';
 for(const ticker of selectedSymbols()){
  const a=rows.filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));if(!a.length)continue;
  traces.push({x:a.map(r=>r.date),y:a.map(r=>r[metric]),type:'scatter',mode:'lines',name:ticker+' '+(metric==='close'?'Close':'Adjusted Close'),line:{color:COLORS[ticker],width:2.4},hovertemplate:'%{x|%b %d, %Y}<br>'+ticker+': $%{y:,.2f}<extra></extra>'});
  if(frequency==='daily'&&metric==='close')for(const [key,label,color,dash] of [['ma20','20-day average','#ed9b40','dot'],['ma200','200-day average','#8a64ea','dash']])traces.push({x:a.map(r=>r.date),y:a.map(r=>r[key]),type:'scatter',mode:'lines',name:ticker+' '+label,line:{color,width:1.5,dash},hovertemplate:'%{x|%b %d, %Y}<br>'+label+': $%{y:,.2f}<extra></extra>'});
 }
 const base=themedLayout(),yaxis={...base.yaxis,tickformat:'$,.0f'},tc=themeColors();
 Plotly.react('priceChart',traces,{...base,yaxis,xaxis:{...base.xaxis,type:'date',rangeslider:{visible:false},rangeselector:{buttons:[{count:1,label:'1y',step:'year',stepmode:'backward'},{count:3,label:'3y',step:'year',stepmode:'backward'},{step:'all',label:'All'}],font:{size:9,color:tc.ink},bgcolor:tc.range,activecolor:'#dcefe1'}},legend:{...base.legend,y:-.25}},plotCfg);
}
function renderVolume(){
 const rows=MARKET_DATA.weekly.filter(inRange), traces=[];
 for(const ticker of selectedSymbols()){const a=rows.filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));traces.push({x:a.map(r=>r.date),y:a.map(r=>r.volume),type:'bar',name:ticker,marker:{color:COLORS[ticker]},opacity:.86,hovertemplate:'%{x|%b %d, %Y}<br>'+ticker+': %{y:,.0f} shares<extra></extra>'})}
 const base=themedLayout();Plotly.react('volumeChart',traces,{...base,barmode:'group',xaxis:{...base.xaxis,type:'date'},yaxis:{...base.yaxis,tickformat:'.2s',title:{text:'Shares',font:{size:10}}},legend:{...base.legend,y:-.18}},plotCfg);
}
function renderFrequency(){
 const traces=[];
 for(const frequency of ['weekly','monthly'])for(const ticker of selectedSymbols()){const a=MARKET_DATA[frequency].filter(inRange).filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));const initial=a.find(r=>r.adjClose);traces.push({x:a.map(r=>r.date),y:a.map(r=>initial?100*r.adjClose/initial.adjClose:null),type:'scatter',mode:'lines',name:ticker+' · '+frequency,line:{color:COLORS[ticker],width:2.2,dash:frequency==='weekly'?'solid':'dash'},hovertemplate:'%{x|%b %Y}<br>'+ticker+' '+frequency+': %{y:.1f}<extra></extra>'})}
 const base=themedLayout();Plotly.react('frequencyChart',traces,{...base,yaxis:{...base.yaxis,tickformat:'.0f',title:{text:'Growth of $100',font:{size:10}}},xaxis:{...base.xaxis,type:'date'},legend:{...base.legend,y:-.2}},plotCfg);
}
function render(){const rows=MARKET_DATA[$('frequency').value].filter(inRange);setKpis(rows);renderPrice();renderVolume();renderFrequency()}
function init(){if(!window.Plotly){$('plotly-error').style.display='block';return} $('from').min=dates[0];$('from').max=dates.at(-1);$('to').min=dates[0];$('to').max=dates.at(-1);$('from').value=dates[0];$('to').value=dates.at(-1);$('coverageRange').textContent=new Date(dates[0]+'T00:00:00').toLocaleDateString('en-US',{month:'short',year:'numeric'})+' — '+new Date(dates.at(-1)+'T00:00:00').toLocaleDateString('en-US',{month:'short',year:'numeric'});$('aaplRows').textContent=MARKET_DATA.daily.filter(r=>r.ticker==='AAPL').length.toLocaleString();$('msftRows').textContent=MARKET_DATA.daily.filter(r=>r.ticker==='MSFT').length.toLocaleString();['ticker','frequency','metric','from','to'].forEach(id=>$(id).addEventListener('change',()=>{if($('from').value>$('to').value){const v=$('from').value;$('from').value=$('to').value;$('to').value=v}render()}));$('marketSearch').addEventListener('change',e=>{const q=e.target.value.toLowerCase();$('ticker').value=q.includes('msft')||q.includes('microsoft')?'MSFT':q.includes('aapl')||q.includes('apple')?'AAPL':'ALL';render()});$('marketSearch').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();$('marketSearch').dispatchEvent(new Event('change'))}});$('themeToggle').addEventListener('click',()=>{const dark=document.documentElement.dataset.theme!=='dark';document.documentElement.dataset.theme=dark?'dark':'light';$('themeToggle').setAttribute('aria-label',dark?'Switch to light theme':'Switch to dark theme');localStorage.setItem('stock-dashboard-theme',dark?'dark':'light');render()});const saved=localStorage.getItem('stock-dashboard-theme');if(saved==='dark'){document.documentElement.dataset.theme='dark';$('themeToggle').setAttribute('aria-label','Switch to light theme')}render()}
init();
</script></body></html>'''.replace("__DATA__", embedded).replace("__UPDATED__", pd.Timestamp(latest).strftime("%b %d, %Y"))
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    (DOCS / "dashboard-data.json").write_text(embedded, encoding="utf-8")


def write_preview() -> None:
    frame = pd.read_csv(DATA / "stock_prices_daily.csv", parse_dates=["Date"])
    months = pd.read_csv(DATA / "stock_prices_monthly.csv", parse_dates=["Date"])
    companies = {"AAPL": "Apple", "MSFT": "Microsoft"}
    canvas, panel, muted = "#e9ebe9", "#fdfdfc", "#646d67"
    ink, grid, rail = "#131a15", "#e7ebe7", "#f5f6f5"
    green, blue = "#1d7347", "#6e9cc4"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig = plt.figure(figsize=(16, 9), facecolor=canvas)
    fig.patches.append(FancyBboxPatch((.185,.02),.805,.96,transform=fig.transFigure,boxstyle="round,pad=.006,rounding_size=.025",facecolor="#f5f6f5",edgecolor="#e3e7e4",linewidth=.7,zorder=-2))
    fig.patches.append(FancyBboxPatch((.012,.02),.16,.96,transform=fig.transFigure,boxstyle="round,pad=.006,rounding_size=.025",facecolor=rail,edgecolor="#e3e7e4",linewidth=.7,zorder=-1))
    fig.patches.append(FancyBboxPatch((.027,.92),.038,.052,transform=fig.transFigure,boxstyle="round,pad=.002,rounding_size=.012",facecolor=green,edgecolor="none",zorder=2))
    fig.text(.035, .938, "TC", color="white", fontsize=10, weight="bold")
    fig.text(.076, .949, "Triparna Chatterjee", color=ink, fontsize=9, weight="bold")
    fig.text(.076, .925, "Market analysis", color=muted, fontsize=7)
    fig.text(.032, .866, "WORKSPACE", color="#89928c", fontsize=7, weight="bold")
    fig.text(.045, .822, "Overview", color=green, fontsize=9, weight="bold", bbox={"boxstyle":"round,pad=.55", "facecolor":"#e9ede9", "edgecolor":"none"})
    fig.text(.045, .768, "Price trends", color="#647069", fontsize=9)
    fig.text(.045, .714, "Trading volume", color="#647069", fontsize=9)
    fig.text(.045, .660, "Performance", color="#647069", fontsize=9)
    fig.text(.205, .955, "MARKET ANALYSIS  /  OVERVIEW", color="#68726b", fontsize=8, weight="bold")
    fig.text(.205, .895, "Market overview", color=ink, fontsize=24, weight="bold")
    fig.text(.205, .858, "Price trends and trading activity for Apple and Microsoft.", color=muted, fontsize=9)
    fig.text(.205, .795, "AAPL  Apple", color=ink, fontsize=8, bbox={"boxstyle":"round,pad=.5", "facecolor":panel, "edgecolor":"#e3e7e4"})
    fig.text(.29, .795, "MSFT  Microsoft", color=ink, fontsize=8, bbox={"boxstyle":"round,pad=.5", "facecolor":panel, "edgecolor":"#e3e7e4"})
    axes = [fig.add_axes(pos, facecolor=panel) for pos in [(.205,.66,.175,.10),(.395,.66,.175,.10),(.585,.66,.175,.10),(.775,.66,.185,.10),(.205,.31,.755,.29),(.205,.065,.755,.195)]]
    end = frame["Date"].max()
    latest_aapl=frame[frame.Ticker=="AAPL"].sort_values("Date").iloc[-1]
    latest_msft=frame[frame.Ticker=="MSFT"].sort_values("Date").iloc[-1]
    returns=frame.sort_values("Date").groupby("Ticker")["Adj Close"].agg(lambda values: values.iloc[-1]/values.iloc[0]-1)
    metrics=[
        ("LATEST CLOSE · AAPL",latest_aapl["Adj Close"],f"MSFT close: ${latest_msft['Adj Close']:,.2f}"),
        ("AVERAGE PERIOD RETURN",f"{returns.mean()*100:+.1f}%","Adjusted close · full history"),
        ("TRADING VOLUME",f"{frame['Volume'].sum()/1e9:.1f}B","Shares · full history"),
        ("TRADING SESSIONS",f"{len(frame):,}","Daily observations"),
    ]
    for idx, (label, value, note) in enumerate(metrics):
        ax=axes[idx];ax.set_xticks([]);ax.set_yticks([])
        ax.set_facecolor(green if idx==0 else panel)
        for sp in ax.spines.values():sp.set_visible(False)
        primary="#d8eadf" if idx==0 else muted
        value_color="white" if idx==0 else ink
        display=f"${value:,.2f}" if isinstance(value,(int,float)) and "CLOSE" in label else str(value)
        ax.text(.08,.72,label,transform=ax.transAxes,color=primary,fontsize=7,weight="bold")
        ax.text(.08,.34,display,transform=ax.transAxes,color=value_color,fontsize=16,weight="bold")
        ax.text(.08,.08,note,transform=ax.transAxes,color=primary if idx==0 else muted,fontsize=7)
    ax=axes[4]
    for ticker,name,color in [("AAPL","Apple",green),("MSFT","Microsoft",blue)]:
        part=frame[frame.Ticker==ticker].sort_values("Date").copy()
        part["Indexed"] = 100*part["Adj Close"]/part["Adj Close"].iloc[0]
        ax.plot(part.Date,part.Indexed,label=name,color=color,lw=2)
    ax.set_title("PRICE TREND  ·  GROWTH OF $100",loc="left",color=ink,fontsize=10,weight="bold",pad=12)
    ax.set_ylabel("Indexed value",color=muted);ax.tick_params(colors=muted,labelsize=8);ax.grid(color=grid,alpha=1);ax.legend(frameon=False,labelcolor=ink,loc="upper left",ncol=2)
    for sp in ax.spines.values():sp.set_color("#e3e6ea")
    ax.xaxis.set_major_locator(mdates.YearLocator());ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(frame.Date.min(), end)
    ax=axes[5]
    pivot=months.pivot(index="Date",columns="Ticker",values="Volume")/1e9
    ax.bar(pivot.index,pivot.get("AAPL",pd.Series(index=pivot.index,dtype=float)),width=17,color=green,label="Apple")
    ax.bar(pivot.index,pivot.get("MSFT",pd.Series(index=pivot.index,dtype=float)),width=9,color=blue,label="Microsoft")
    ax.set_title("MONTHLY TRADING VOLUME",loc="left",color=ink,fontsize=10,weight="bold",pad=10)
    ax.set_ylabel("Shares (billions)",color=muted);ax.tick_params(colors=muted,labelsize=8);ax.grid(axis="y",color=grid,alpha=1);ax.legend(frameon=False,labelcolor=ink,loc="upper left",ncol=2)
    ax.set_xlim(months.Date.min(), end)
    for sp in ax.spines.values():sp.set_color("#e3e6ea")
    fig.text(.205,.018,"Market data: Yahoo Finance  ·  Pandas  ·  Power BI",color=muted,fontsize=8)
    ASSETS.mkdir(parents=True,exist_ok=True)
    fig.savefig(ASSETS/"stock-analysis-dashboard.png",dpi=150,facecolor=fig.get_facecolor(),bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    write_dashboard()
    write_preview()
    print(f"Built {DOCS / 'index.html'} and {ASSETS / 'stock-analysis-dashboard.png'}")
