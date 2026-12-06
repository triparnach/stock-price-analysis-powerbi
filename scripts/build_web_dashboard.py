"""Build a recruiter-facing interactive web preview and README screenshot."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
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
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root{color-scheme:dark;--bg:#080d17;--card:#101827;--card2:#121e30;--ink:#f3f6fc;--muted:#94a3b8;--line:#253247;--blue:#8ba7ff;--teal:#52dcc0;--purple:#b49aff;--shadow:0 18px 48px rgba(0,0,0,.18)}
    *{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 12% -14%,#1a2c4a 0,transparent 38%),radial-gradient(ellipse at 92% 4%,#122d31 0,transparent 28%),var(--bg);color:var(--ink);font-family:'DM Sans',sans-serif;min-height:100vh}
    .shell{max-width:1510px;margin:auto;padding:30px 42px 48px}.top{display:flex;align-items:center;justify-content:space-between;gap:18px;margin-bottom:30px}
    .brand{display:flex;align-items:center;gap:13px}.mark{width:48px;height:48px;border-radius:15px;background:linear-gradient(145deg,#7d9cff,#4bd5bd);display:grid;place-items:center;color:#0b1422;font:800 16px Manrope;letter-spacing:-.8px;box-shadow:0 9px 28px #52dcc02e}
    h1,h2,h3,p{margin:0}.brand h1{font:800 18px Manrope;letter-spacing:-.35px}.brand p{font-size:11px;color:#8493a9;margin-top:4px}.top-right{display:flex;align-items:center;gap:12px;color:var(--muted);font-size:11px}
    .live{display:inline-flex;align-items:center;gap:8px;padding:8px 12px;background:#10251f;border:1px solid #1b4639;border-radius:99px;color:#65dfb4;font-weight:700;letter-spacing:.1px}.live:before{content:'';width:7px;height:7px;border-radius:50%;background:#55dfad;box-shadow:0 0 12px #55dfad}
    .hero{display:flex;justify-content:space-between;align-items:center;gap:24px;margin:0 0 20px;padding:25px 27px;border:1px solid #29384d;border-radius:20px;background:linear-gradient(112deg,rgba(19,31,50,.97),rgba(13,25,39,.94) 58%,rgba(13,37,38,.82));box-shadow:var(--shadow);position:relative;overflow:hidden}.hero:after{content:'';position:absolute;right:15%;top:-170px;width:380px;height:380px;border-radius:50%;background:radial-gradient(circle,#32c6a522,transparent 67%);pointer-events:none}.eyebrow{font-size:10px;letter-spacing:1.7px;text-transform:uppercase;color:#76d8c1;font-weight:700;margin-bottom:9px}.hero h2{font:800 clamp(27px,3vw,36px) Manrope;letter-spacing:-1.15px}.hero p{color:#a2afc2;margin-top:8px;font-size:13px}.hero-tags{display:flex;align-items:center;gap:9px;position:relative;z-index:1}.hero-tag{display:inline-flex;align-items:center;gap:8px;border:1px solid #304159;background:#111e30;border-radius:10px;padding:9px 11px;font-size:11px;color:#dce5f3;font-weight:600}.hero-tag i{display:block;width:7px;height:7px;border-radius:50%;background:var(--tag-color)}
    .filters{display:flex;align-items:end;gap:11px;flex-wrap:wrap;background:linear-gradient(110deg,#111a29,#101a28);border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin-bottom:15px;box-shadow:var(--shadow)}.field{display:flex;flex-direction:column;gap:6px}.field label{font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#8594a9}select,input{height:38px;padding:0 11px;border:1px solid #2b3a50;border-radius:9px;background:#0c1523;color:#e7edf7;font:500 12px 'DM Sans';outline:none;color-scheme:dark}select:focus,input:focus{border-color:#6c8af7;box-shadow:0 0 0 3px #5274f829}select:hover,input:hover{border-color:#465a75}
    .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin-bottom:15px}.kpi,.panel{background:linear-gradient(145deg,rgba(19,29,45,.98),rgba(14,23,37,.98));border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}.kpi{padding:17px 18px 16px;position:relative;overflow:hidden;min-height:113px}.kpi:before{content:'';position:absolute;left:0;right:0;top:0;height:2px;background:linear-gradient(90deg,var(--accent,#7d9cff),transparent 78%)}.kpi:after{content:'';position:absolute;width:112px;height:112px;border-radius:50%;right:-52px;bottom:-75px;background:var(--glow,#8ba7ff18);filter:blur(3px)}.kpi:nth-child(2){--accent:#55d8ba;--glow:#52dcc018}.kpi:nth-child(3){--accent:#e7b66a;--glow:#e7b66a15}.kpi:nth-child(4){--accent:#b59aff;--glow:#b59aff18}.kpi-label{color:#99a7bb;font-size:10px;font-weight:600;letter-spacing:.2px;position:relative;z-index:1}.kpi-value{font:800 clamp(20px,2vw,25px) Manrope;margin-top:10px;letter-spacing:-.65px;position:relative;z-index:1;color:#f5f7fc}.kpi-note{font-size:10px;color:#8492a7;margin-top:5px;position:relative;z-index:1}
    .grid{display:grid;grid-template-columns:1.55fr 1fr;gap:14px;margin-bottom:14px}.panel{padding:17px 18px;min-width:0}.panel-head{display:flex;align-items:start;justify-content:space-between;gap:16px;margin-bottom:8px}.panel h3{font:700 13px Manrope;letter-spacing:.05px}.panel-head p{font-size:10px;color:#8998ad;margin-top:5px}.legend-note{color:#78889e;font-size:9px;white-space:nowrap}.chart{width:100%;height:340px}.chart.short{height:292px}.footer{display:flex;justify-content:space-between;gap:20px;color:#79889d;font-size:10px;margin-top:18px;padding:0 2px}.footer a{color:#8ba7ff;text-decoration:none;font-weight:700}.footer a:hover{color:#b6c5ff;text-decoration:underline}.error{display:none;margin:16px 0;padding:16px;border:1px solid #664324;border-radius:12px;color:#f3c27c;background:#241a10}
    @media(max-width:950px){.shell{padding:24px 20px 40px}.grid{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,1fr)}.chart{height:310px}}
    @media(max-width:560px){.shell{padding:16px 12px 30px}.top{margin-bottom:19px}.brand{gap:10px}.mark{width:42px;height:42px}.brand h1{font-size:15px}.hero{align-items:start;flex-direction:column;padding:21px 18px}.hero h2{font-size:27px}.hero-tags{flex-wrap:wrap}.top-right{display:none}.kpis{gap:8px}.kpi{padding:13px 12px;min-height:100px}.kpi-value{font-size:18px}.kpi-note{font-size:9px}.filters{gap:9px;padding:12px}.field{flex:1;min-width:125px}.panel{padding:14px 10px}.panel-head{gap:8px}.legend-note{display:none}.chart{height:285px}.chart.short{height:270px}.footer{flex-direction:column}}
  </style>
</head>
<body><main class="shell">
  <header class="top"><div class="brand"><div class="mark">TC</div><div><h1>Triparna Chatterjee</h1><p>Stock Price Analysis · Pandas + Power BI</p></div></div><div class="top-right"><span class="live">Data through __UPDATED__</span></div></header>
  <section class="hero"><div><div class="eyebrow">Equity markets&nbsp; / &nbsp;2021—2026</div><h2>Stock Price Analysis</h2><p>Historical prices, returns and trading activity for Apple and Microsoft.</p></div><div class="hero-tags"><span class="hero-tag"><i style="--tag-color:#8ba7ff"></i>NASDAQ&nbsp; AAPL</span><span class="hero-tag"><i style="--tag-color:#52dcc0"></i>NASDAQ&nbsp; MSFT</span></div></section>
  <section class="filters" aria-label="Dashboard filters"><div class="field"><label for="ticker">Company</label><select id="ticker"><option value="ALL">Compare both</option><option value="AAPL">Apple (AAPL)</option><option value="MSFT">Microsoft (MSFT)</option></select></div><div class="field"><label for="frequency">Price frequency</label><select id="frequency"><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></div><div class="field"><label for="metric">Price field</label><select id="metric"><option value="close" selected>Close</option><option value="adjClose">Adjusted close</option></select></div><div class="field"><label for="from">From</label><input type="date" id="from"></div><div class="field"><label for="to">To</label><input type="date" id="to"></div></section>
  <section class="kpis"><article class="kpi" style="--tint:#edf1ff"><div class="kpi-label" id="latestLabel">Latest close</div><div class="kpi-value" id="latest">—</div><div class="kpi-note" id="latestNote">Selected company</div></article><article class="kpi"><div class="kpi-label" id="returnLabel">Period return</div><div class="kpi-value" id="return">—</div><div class="kpi-note">Selected date range</div></article><article class="kpi" style="--tint:#fff4e6"><div class="kpi-label">Trading volume</div><div class="kpi-value" id="volume">—</div><div class="kpi-note">Shares traded in range</div></article><article class="kpi" style="--tint:#f2edff"><div class="kpi-label">Sessions analyzed</div><div class="kpi-value" id="sessions">—</div><div class="kpi-note" id="sessionsNote">Across selected companies</div></article></section>
  <div id="plotly-error" class="error">Charts need an internet connection to load Plotly. The data and Power BI project are available in the GitHub repository.</div>
  <section class="grid"><article class="panel"><div class="panel-head"><div><h3>Price trend & moving averages</h3><p id="priceSubtitle">Daily close · 20 and 200 trading-day averages</p></div><span class="legend-note">Scroll or drag to zoom</span></div><div id="priceChart" class="chart"></div></article><article class="panel"><div class="panel-head"><div><h3>Trading volume</h3><p>Weekly shares traded by company</p></div><span class="legend-note">Weekly totals</span></div><div id="volumeChart" class="chart"></div></article></section>
  <section class="panel"><div class="panel-head"><div><h3>Weekly and monthly performance</h3><p>Price performance indexed to 100 at the start of the selected range</p></div></div><div id="frequencyChart" class="chart short"></div></section>
  <footer class="footer"><span>Market data: Yahoo Finance · Portfolio project by Triparna Chatterjee</span><span><a href="https://github.com/triparnach/stock-price-analysis-powerbi">Source code & Power BI project ↗</a></span></footer>
</main>
<script>
const MARKET_DATA = __DATA__;
const COLORS={AAPL:'#8ba7ff',MSFT:'#52dcc0'};
const $=id=>document.getElementById(id);
const dates=MARKET_DATA.daily.map(r=>r.date).sort();
const symbols=['AAPL','MSFT'];
const fmtMoney=v=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(v);
const fmtNum=v=>new Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:1}).format(v);
const fmtPct=v=>(v>=0?'+':'')+(v*100).toFixed(2)+'%';
const plotCfg={responsive:true,displaylogo:false,modeBarButtonsToRemove:['lasso2d','select2d']};
const baseLayout={paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{family:'DM Sans, sans-serif',color:'#9aa8bc',size:10},margin:{l:54,r:18,t:8,b:45},legend:{orientation:'h',y:-.22,x:0,font:{color:'#aebbd0',size:9}},hovermode:'x unified',hoverlabel:{bgcolor:'#1a2639',bordercolor:'#34445d',font:{color:'#f3f6fc'}},xaxis:{gridcolor:'#253247',linecolor:'#34445d',showline:true,tickfont:{size:9,color:'#8d9bb0'}},yaxis:{gridcolor:'#253247',zerolinecolor:'#34445d',tickfont:{size:9,color:'#8d9bb0'},tickformat:'$,.0f'}};
function selectedSymbols(){return $('ticker').value==='ALL'?symbols:[$('ticker').value]}
function inRange(r){return r.date>=$('from').value&&r.date<=$('to').value}
function setKpis(rows){
 const dayRows=MARKET_DATA.daily.filter(inRange), sel=selectedSymbols();
 const priceKey=$('metric').value;
 let latest=[],first=[],last=[],vol=0,count=0;
 for(const ticker of sel){const a=dayRows.filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));if(!a.length)continue;first.push(a[0]);last.push(a.at(-1));latest.push(a.at(-1));vol+=a.reduce((s,r)=>s+(r.volume||0),0);count+=a.length}
 $('latestLabel').textContent=priceKey==='close'?'Latest close':'Latest adjusted close';
 $('latest').textContent=latest.length?latest.map(r=>latest.length===1?fmtMoney(r[priceKey]):r.ticker+' '+fmtMoney(r[priceKey])).join(' · '):'—';
 $('latestNote').textContent=latest.length===1?latest[0].company+' · '+latest[0].date:latest.length?latest[0].date+' · AAPL / MSFT':'No rows in range';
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
 const yaxis={...baseLayout.yaxis,tickformat:'$,.0f'};
 Plotly.react('priceChart',traces,{...baseLayout,yaxis,xaxis:{...baseLayout.xaxis,type:'date',rangeslider:{visible:false},rangeselector:{buttons:[{count:1,label:'1y',step:'year',stepmode:'backward'},{count:3,label:'3y',step:'year',stepmode:'backward'},{step:'all',label:'All'}],font:{size:9,color:'#aebbd0'},bgcolor:'#1a2639',activecolor:'#344763'}},legend:{...baseLayout.legend,y:-.25}},plotCfg);
}
function renderVolume(){
 const rows=MARKET_DATA.weekly.filter(inRange), traces=[];
 for(const ticker of selectedSymbols()){const a=rows.filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));traces.push({x:a.map(r=>r.date),y:a.map(r=>r.volume),type:'bar',name:ticker,marker:{color:COLORS[ticker]},opacity:.86,hovertemplate:'%{x|%b %d, %Y}<br>'+ticker+': %{y:,.0f} shares<extra></extra>'})}
 Plotly.react('volumeChart',traces,{...baseLayout,barmode:'group',xaxis:{...baseLayout.xaxis,type:'date'},yaxis:{...baseLayout.yaxis,tickformat:'.2s',title:{text:'Shares',font:{size:10}}},legend:{...baseLayout.legend,y:-.18}},plotCfg);
}
function renderFrequency(){
 const traces=[];
 for(const frequency of ['weekly','monthly'])for(const ticker of selectedSymbols()){const a=MARKET_DATA[frequency].filter(inRange).filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));const initial=a.find(r=>r.adjClose);traces.push({x:a.map(r=>r.date),y:a.map(r=>initial?100*r.adjClose/initial.adjClose:null),type:'scatter',mode:'lines',name:ticker+' · '+frequency,line:{color:COLORS[ticker],width:2.2,dash:frequency==='weekly'?'solid':'dash'},hovertemplate:'%{x|%b %Y}<br>'+ticker+' '+frequency+': %{y:.1f}<extra></extra>'})}
 Plotly.react('frequencyChart',traces,{...baseLayout,yaxis:{...baseLayout.yaxis,tickformat:'.0f',title:{text:'Growth of $100',font:{size:10}}},xaxis:{...baseLayout.xaxis,type:'date'},legend:{...baseLayout.legend,y:-.2}},plotCfg);
}
function render(){const rows=MARKET_DATA[$('frequency').value].filter(inRange);setKpis(rows);renderPrice();renderVolume();renderFrequency()}
function init(){if(!window.Plotly){$('plotly-error').style.display='block';return} $('from').min=dates[0];$('from').max=dates.at(-1);$('to').min=dates[0];$('to').max=dates.at(-1);$('from').value=dates[0];$('to').value=dates.at(-1);['ticker','frequency','metric','from','to'].forEach(id=>$(id).addEventListener('change',()=>{if($('from').value>$('to').value){const v=$('from').value;$('from').value=$('to').value;$('to').value=v}render()}));render()}
init();
</script></body></html>'''.replace("__DATA__", embedded).replace("__UPDATED__", pd.Timestamp(latest).strftime("%b %d, %Y"))
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    (DOCS / "dashboard-data.json").write_text(embedded, encoding="utf-8")


def write_preview() -> None:
    frame = pd.read_csv(DATA / "stock_prices_daily.csv", parse_dates=["Date"])
    months = pd.read_csv(DATA / "stock_prices_monthly.csv", parse_dates=["Date"])
    companies = {"AAPL": "Apple", "MSFT": "Microsoft"}
    navy, panel, muted = "#10192c", "#18243a", "#a8b4c8"
    blue, teal = "#7191ff", "#48d5bc"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fig = plt.figure(figsize=(15, 9), facecolor=navy)
    fig.text(.055, .94, "TRIPARNA CHATTERJEE   /   FINANCIAL DATA", color=blue, fontsize=10, weight="bold")
    fig.text(.055, .885, "Stock Price Analysis", color="white", fontsize=24, weight="bold")
    fig.text(.055, .845, "Apple (AAPL)  ·  Microsoft (MSFT)  ·  Historical market performance", color=muted, fontsize=10)
    axes = [fig.add_axes(pos, facecolor=panel) for pos in [(0.055,.68,.205,.105),(0.275,.68,.205,.105),(0.495,.68,.205,.105),(0.715,.68,.23,.105),(0.055,.32,.89,.30),(0.055,.07,.89,.20)]]
    end = frame["Date"].max()
    for idx, (label, value, note) in enumerate([
        ("LATEST AAPL CLOSE", frame[frame.Ticker=="AAPL"].sort_values("Date").iloc[-1]["Adj Close"], end.strftime("As of %b %d, %Y")),
        ("LATEST MSFT CLOSE", frame[frame.Ticker=="MSFT"].sort_values("Date").iloc[-1]["Adj Close"], end.strftime("As of %b %d, %Y")),
        ("TRADING DAYS", frame.groupby("Ticker").size().iloc[0], "Each company"),
        ("HISTORY", "2021–"+str(end.year), "Daily / weekly / monthly"),
    ]):
        ax=axes[idx];ax.set_xticks([]);ax.set_yticks([])
        for sp in ax.spines.values():sp.set_visible(False)
        ax.text(.08,.72,label,transform=ax.transAxes,color=muted,fontsize=8,weight="bold")
        display=f"${value:,.2f}" if isinstance(value,(int,float)) and "CLOSE" in label else f"{int(value):,}" if isinstance(value,(int,float)) else value
        ax.text(.08,.34,display,transform=ax.transAxes,color="white",fontsize=17,weight="bold")
        ax.text(.08,.08,note,transform=ax.transAxes,color=muted,fontsize=8)
    ax=axes[4]
    for ticker,name,color in [("AAPL","Apple",blue),("MSFT","Microsoft",teal)]:
        part=frame[frame.Ticker==ticker].sort_values("Date").copy()
        part["Indexed"] = 100*part["Adj Close"]/part["Adj Close"].iloc[0]
        ax.plot(part.Date,part.Indexed,label=name,color=color,lw=2)
    ax.set_title("LONG-TERM PRICE PERFORMANCE  ·  GROWTH OF $100",loc="left",color="white",fontsize=10,weight="bold",pad=12)
    ax.set_ylabel("Indexed value",color=muted);ax.tick_params(colors=muted,labelsize=8);ax.grid(color="#2a3952",alpha=.65);ax.legend(frameon=False,labelcolor="white",loc="upper left",ncol=2)
    for sp in ax.spines.values():sp.set_color("#2a3952")
    ax.xaxis.set_major_locator(mdates.YearLocator());ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(frame.Date.min(), end)
    ax=axes[5]
    pivot=months.pivot(index="Date",columns="Ticker",values="Volume")/1e9
    ax.bar(pivot.index,pivot.get("AAPL",pd.Series(index=pivot.index,dtype=float)),width=17,color=blue,label="Apple")
    ax.bar(pivot.index,pivot.get("MSFT",pd.Series(index=pivot.index,dtype=float)),width=9,color=teal,label="Microsoft")
    ax.set_title("MONTHLY TRADING VOLUME",loc="left",color="white",fontsize=10,weight="bold",pad=10)
    ax.set_ylabel("Shares (billions)",color=muted);ax.tick_params(colors=muted,labelsize=8);ax.grid(axis="y",color="#2a3952",alpha=.55);ax.legend(frameon=False,labelcolor="white",loc="upper left",ncol=2)
    ax.set_xlim(months.Date.min(), end)
    for sp in ax.spines.values():sp.set_color("#2a3952")
    fig.text(.055,.018,"Built by Triparna Chatterjee  ·  Pandas  ·  Power BI",color=muted,fontsize=8)
    ASSETS.mkdir(parents=True,exist_ok=True)
    fig.savefig(ASSETS/"stock-analysis-dashboard.png",dpi=150,facecolor=fig.get_facecolor(),bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    write_dashboard()
    write_preview()
    print(f"Built {DOCS / 'index.html'} and {ASSETS / 'stock-analysis-dashboard.png'}")
