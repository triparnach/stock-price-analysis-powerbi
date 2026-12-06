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
  <title>Stock Market Explorer | Triparna Chatterjee</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root{--bg:#f3f6fb;--card:#fff;--ink:#101828;--muted:#667085;--line:#e7ebf2;--navy:#14213d;--blue:#5274f8;--teal:#24b8a7;--purple:#8a64ea;--shadow:0 8px 28px rgba(16,24,40,.055)}
    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:'DM Sans',sans-serif}
    .shell{max-width:1440px;margin:auto;padding:32px 36px 52px}.top{display:flex;align-items:center;justify-content:space-between;gap:18px;margin-bottom:26px}
    .brand{display:flex;align-items:center;gap:13px}.mark{width:46px;height:46px;border-radius:15px;background:linear-gradient(145deg,#5274f8,#8a64ea);display:grid;place-items:center;color:#fff;font:800 20px Manrope;box-shadow:0 7px 16px #5274f84d}
    h1,h2,h3,p{margin:0}.brand h1{font:800 21px Manrope;letter-spacing:-.5px}.brand p{font-size:12px;color:var(--muted);margin-top:3px}.top-right{display:flex;align-items:center;gap:12px;color:var(--muted);font-size:12px}
    .live{display:inline-flex;align-items:center;gap:7px;padding:8px 11px;background:#eaf8f2;border-radius:99px;color:#087d58;font-weight:700}.live:before{content:'';width:7px;height:7px;border-radius:50%;background:#18ae74}
    .hero{display:flex;justify-content:space-between;align-items:end;gap:24px;margin:0 0 22px}.eyebrow{font-size:11px;letter-spacing:1.4px;text-transform:uppercase;color:var(--blue);font-weight:700;margin-bottom:8px}.hero h2{font:800 clamp(26px,3vw,34px) Manrope;letter-spacing:-1px}.hero p{color:var(--muted);margin-top:8px;font-size:14px}.source-tag{border:1px solid var(--line);background:#fff;border-radius:10px;padding:10px 13px;font-size:12px;color:#475467;white-space:nowrap}
    .filters{display:flex;align-items:end;gap:12px;flex-wrap:wrap;background:#fff;border:1px solid var(--line);border-radius:16px;padding:15px 17px;margin-bottom:17px;box-shadow:var(--shadow)}.field{display:flex;flex-direction:column;gap:6px}.field label{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.7px;color:var(--muted)}select,input{height:38px;padding:0 11px;border:1px solid #d9dee8;border-radius:9px;background:#fff;color:#273246;font:500 13px 'DM Sans';outline:none}select:focus,input:focus{border-color:var(--blue);box-shadow:0 0 0 3px #5274f81c}.helper{margin-left:auto;color:var(--muted);font-size:11px;padding-bottom:9px}
    .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:17px}.kpi,.panel{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}.kpi{padding:18px 19px;position:relative;overflow:hidden}.kpi:after{content:'';position:absolute;width:80px;height:80px;border-radius:50%;right:-22px;top:-30px;background:var(--tint,#edf1ff)}.kpi-label{color:var(--muted);font-size:11px;font-weight:600;position:relative;z-index:1}.kpi-value{font:800 24px Manrope;margin-top:9px;letter-spacing:-.6px;position:relative;z-index:1}.kpi-note{font-size:11px;color:var(--muted);margin-top:5px;position:relative;z-index:1}
    .grid{display:grid;grid-template-columns:1.6fr 1fr;gap:16px;margin-bottom:16px}.panel{padding:18px 19px;min-width:0}.panel-head{display:flex;align-items:start;justify-content:space-between;gap:16px;margin-bottom:10px}.panel h3{font:700 14px Manrope}.panel-head p{font-size:11px;color:var(--muted);margin-top:5px}.legend-note{color:var(--muted);font-size:10px;white-space:nowrap}.chart{width:100%;height:340px}.chart.short{height:300px}.footer{display:flex;justify-content:space-between;gap:20px;color:var(--muted);font-size:11px;margin-top:21px;padding:0 2px}.footer a{color:#4766e9;text-decoration:none;font-weight:700}.footer a:hover{text-decoration:underline}.error{display:none;margin:16px 0;padding:16px;border-radius:12px;color:#91400e;background:#fff4e5}
    @media(max-width:950px){.shell{padding:24px 20px 40px}.grid{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,1fr)}.chart{height:310px}}
    @media(max-width:560px){.shell{padding:18px 13px 32px}.hero{align-items:start;flex-direction:column}.source-tag{white-space:normal}.top-right{display:none}.kpis{gap:9px}.kpi{padding:14px}.kpi-value{font-size:21px}.filters{gap:10px}.field{flex:1;min-width:130px}.helper{margin:0;width:100%;padding-bottom:0}.panel{padding:14px 10px}.chart{height:285px}.chart.short{height:270px}.footer{flex-direction:column}}
  </style>
</head>
<body><main class="shell">
  <header class="top"><div class="brand"><div class="mark">T</div><div><h1>MarketLens</h1><p>Stock performance • data story by Triparna Chatterjee</p></div></div><div class="top-right"><span>Daily market data</span><span class="live">Interactive dashboard</span></div></header>
  <section class="hero"><div><div class="eyebrow">Market overview</div><h2>Two companies. One clear view.</h2><p>Explore price trends, moving averages, returns, and trading activity.</p></div><div class="source-tag">AAPL · Apple&nbsp;&nbsp; | &nbsp;&nbsp;MSFT · Microsoft</div></section>
  <section class="filters" aria-label="Dashboard filters"><div class="field"><label for="ticker">Company</label><select id="ticker"><option value="ALL">Compare both</option><option value="AAPL">Apple (AAPL)</option><option value="MSFT">Microsoft (MSFT)</option></select></div><div class="field"><label for="frequency">Price frequency</label><select id="frequency"><option value="daily">Daily</option><option value="weekly">Weekly</option><option value="monthly">Monthly</option></select></div><div class="field"><label for="metric">Price field</label><select id="metric"><option value="close" selected>Close</option><option value="adjClose">Adjusted close</option></select></div><div class="field"><label for="from">From</label><input type="date" id="from"></div><div class="field"><label for="to">To</label><input type="date" id="to"></div><div class="helper">Change any filter to update the full dashboard</div></section>
  <section class="kpis"><article class="kpi" style="--tint:#edf1ff"><div class="kpi-label" id="latestLabel">Latest close</div><div class="kpi-value" id="latest">—</div><div class="kpi-note" id="latestNote">Selected company</div></article><article class="kpi"><div class="kpi-label" id="returnLabel">Period return</div><div class="kpi-value" id="return">—</div><div class="kpi-note">Selected date range</div></article><article class="kpi" style="--tint:#fff4e6"><div class="kpi-label">Trading volume</div><div class="kpi-value" id="volume">—</div><div class="kpi-note">Shares traded in range</div></article><article class="kpi" style="--tint:#f2edff"><div class="kpi-label">Sessions analyzed</div><div class="kpi-value" id="sessions">—</div><div class="kpi-note" id="sessionsNote">Across selected companies</div></article></section>
  <div id="plotly-error" class="error">Charts need an internet connection to load Plotly. The data and Power BI project are available in the GitHub repository.</div>
  <section class="grid"><article class="panel"><div class="panel-head"><div><h3>Price trend & moving averages</h3><p>Daily close with 20-day and 200-day moving averages</p></div><span class="legend-note">Scroll or drag to zoom</span></div><div id="priceChart" class="chart"></div></article><article class="panel"><div class="panel-head"><div><h3>Trading volume comparison</h3><p>Weekly shares traded by company</p></div><span class="legend-note">Weekly totals</span></div><div id="volumeChart" class="chart"></div></article></section>
  <section class="panel"><div class="panel-head"><div><h3>Weekly and monthly context</h3><p>Resampled history makes the long-term pattern easier to read</p></div><span class="legend-note">Select Daily, Weekly, or Monthly above</span></div><div id="frequencyChart" class="chart short"></div></section>
  <footer class="footer"><span>Analysis: Pandas · yfinance · time-series resampling · 20/200 period averages</span><span><a href="https://github.com/triparnach/stock-price-analysis-powerbi">View source, Power BI report & refresh steps on GitHub ↗</a></span></footer>
</main>
<script>
const MARKET_DATA = __DATA__;
const COLORS={AAPL:'#5274f8',MSFT:'#20aa9a'};
const $=id=>document.getElementById(id);
const dates=MARKET_DATA.daily.map(r=>r.date).sort();
const symbols=['AAPL','MSFT'];
const fmtMoney=v=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(v);
const fmtNum=v=>new Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:1}).format(v);
const fmtPct=v=>(v>=0?'+':'')+(v*100).toFixed(2)+'%';
const dateVal=s=>new Date(s+'T00:00:00Z');
const plotCfg={responsive:true,displaylogo:false,modeBarButtonsToRemove:['lasso2d','select2d']};
const baseLayout={paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{family:'DM Sans, sans-serif',color:'#667085',size:10},margin:{l:54,r:18,t:8,b:45},legend:{orientation:'h',y:-.22,x:0},hovermode:'x unified',xaxis:{gridcolor:'#eff2f6',linecolor:'#e7ebf2',showline:true,tickfont:{size:9}},yaxis:{gridcolor:'#eff2f6',zerolinecolor:'#e7ebf2',tickfont:{size:9},tickformat:'$,.0f'}};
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
 for(const ticker of selectedSymbols()){
  const a=rows.filter(r=>r.ticker===ticker).sort((x,y)=>x.date.localeCompare(y.date));if(!a.length)continue;
  traces.push({x:a.map(r=>r.date),y:a.map(r=>r[metric]),type:'scatter',mode:'lines',name:ticker+' '+(metric==='close'?'Close':'Adjusted Close'),line:{color:COLORS[ticker],width:2.4},hovertemplate:'%{x|%b %d, %Y}<br>'+ticker+': $%{y:,.2f}<extra></extra>'});
  if(frequency==='daily'&&metric==='close')for(const [key,label,color,dash] of [['ma20','20-day average','#ed9b40','dot'],['ma200','200-day average','#8a64ea','dash']])traces.push({x:a.map(r=>r.date),y:a.map(r=>r[key]),type:'scatter',mode:'lines',name:ticker+' '+label,line:{color,width:1.5,dash},hovertemplate:'%{x|%b %d, %Y}<br>'+label+': $%{y:,.2f}<extra></extra>'});
 }
 const yaxis={...baseLayout.yaxis,tickformat:'$,.0f'};
 Plotly.react('priceChart',traces,{...baseLayout,yaxis,xaxis:{...baseLayout.xaxis,type:'date',rangeslider:{visible:false},rangeselector:{buttons:[{count:1,label:'1y',step:'year',stepmode:'backward'},{count:3,label:'3y',step:'year',stepmode:'backward'},{step:'all',label:'All'}],font:{size:9},bgcolor:'#f4f6fb',activecolor:'#e3e9ff'}},legend:{...baseLayout.legend,y:-.25}},plotCfg);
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
</script></body></html>'''.replace("__DATA__", embedded)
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
    fig.text(.055, .94, "MARKETLENS   /   STOCK PRICE ANALYSIS", color=blue, fontsize=10, weight="bold")
    fig.text(.055, .885, "Two companies. One clear view.", color="white", fontsize=23, weight="bold")
    fig.text(.055, .845, "Interactive market dashboard  ·  Apple (AAPL)  ·  Microsoft (MSFT)", color=muted, fontsize=10)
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
    fig.text(.055,.018,"Built by Triparna Chatterjee  ·  Pandas + yfinance + Power BI",color=muted,fontsize=8)
    ASSETS.mkdir(parents=True,exist_ok=True)
    fig.savefig(ASSETS/"stock-analysis-dashboard.png",dpi=150,facecolor=fig.get_facecolor(),bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    write_dashboard()
    write_preview()
    print(f"Built {DOCS / 'index.html'} and {ASSETS / 'stock-analysis-dashboard.png'}")
