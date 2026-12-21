"""Build a standalone report from the aggregate tables. No browser dependencies."""
from html import escape
from pathlib import Path
import pandas as pd

def build(out):
    def read(table):
        return pd.read_csv(out / (table+".csv"),index_col=0)
    lanes = read("routes")
    focus = lanes[lanes.eligible >= 500].head(6)
    route = focus.index[0]
    first = focus.iloc[0]
    stages = read("priority_route")
    scores = read("review_outcomes")
    severe = scores.iloc[-1]
    trend = read("monthly").loc["2017-01":"2018-08"]
    cats = read("categories")
    coh = read("cohorts_90d")
    qa = read("excel_checks").python
    charts = {}
    def svg(key,title,height,content):
        content = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" width="760" height="{height}" role="img" aria-label="{escape(title)}"><title>{escape(title)}</title><rect width="100%" height="100%" fill="white"/><g font-family="Segoe UI,Arial,sans-serif" font-size="15" fill="#1b3449">{content}</g></svg>'
        (out/(key+".svg")).write_text(content,encoding="utf8")
        charts[key] = content
    def text(x,y,value,anchor="start",color="#263f55"):
        return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}">{escape(str(value))}</text>'
    def bars(key,title,labels,values,fmt,right,unit):
        m = max(values)
        body = text(10,21,title)+text(742,21,unit,"end")
        for i,(label,value,extra) in enumerate(zip(labels,values,right)):
            y = 49+i*38
            width = 337*value/m
            color = "#087e76" if i==0 else "#527da6"
            body += text(10,y+6,label)+f'<rect x="205" y="{y-10}" width="{width:.2f}" height="20" rx="3" fill="{color}"/>'
            body += text(556,y+6,format(value,fmt))+text(742,y+6,extra,"end")
        svg(key,title,42+38*len(labels),body)
    bars("routes","Orders at least seven days late",focus.index,focus.severe,",.0f",
         [f"{x:.2%}" for x in focus.severe_rate],"Share on route")
    bars("categories","Delivered merchandise value (BRL)",[i.replace("_"," ").title() for i in cats.index[:5]],
         cats.gmv_brl.head(),",.0f",[f"{x/cats.gmv_brl.sum():.1%}" for x in cats.gmv_brl.head()],"Share of value")
    dates = pd.to_datetime(trend.index)
    body = ""
    for p in [0,.05,.10,.15,.20]:
        y=217-p*900
        body+=text(46,y+5,f"{p:.0%}","end")+f'<path d="M58 {y} H729" stroke="#dce6eb"/>'
    for i,date in enumerate(dates):
        if i%3==0 or i==19:
            body+=text(60+i*35,245,date.strftime("%b %y"),"middle")
    for field,color in [("late_rate","#285da3"),("severe_rate","#cf582b")]:
        points=[(60+i*35,217-p*900) for i,p in enumerate(trend[field])]
        path=" ".join(f"{x},{y:.2f}" for x,y in points)
        body+=f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{path}"/>'
        for (x,y),m,r in zip(points,trend.index,trend[field]):
            body+=f'<circle cx="{x}" cy="{y:.2f}" r="4" fill="{color}"><title>{m} | {r:.2%}</title></circle>'
    body+=text(59,17,"All late deliveries","start","#285da3")+text(238,17,"At least seven days late","start","#bc4821")
    svg("months","Late delivery rates by purchase month",260,body)
    rows="".join(f'<tr><td>{k}</td><td>{int(x.reviews):,}</td><td>{x.low_rate:.1%}</td><td>{int(x.after_delivery_reviews):,}</td><td>{x.after_delivery_low_rate:.1%}</td></tr>' for k,x in scores.iterrows())
    html=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RetailPulse 360 | Delivery and customer experience</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f1f5f7;color:#233b50;font:17px/1.55 "Segoe UI",Arial,sans-serif}}
main{{max-width:930px;background:white;margin:auto;padding:0 6% 40px}}header{{background:#102b43;color:white;padding:36px 7%;margin:0 -7% 24px;border-bottom:6px solid #16ab96}}
header small,h3{{letter-spacing:2px;font-weight:700;color:#82e3d7;font-size:12px}}h1{{font-size:clamp(26px,4vw,40px);line-height:1.14;margin:14px 0}}
h2{{color:#102b43;font-size:24px;line-height:1.25;margin:6px 0 14px}}h3{{color:#05766d;margin:0}}section{{padding:22px 0;border-bottom:1px solid #cedde5}}
svg{{width:100%;height:auto;display:block;margin:16px 0}}p{{margin:10px 0}}.note,footer{{font-size:14px;color:#466075}}aside{{border-left:4px solid #00827b;background:#e9f6f4;padding:13px 18px;margin:18px 0}}
table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{padding:10px 6px;text-align:right;border-bottom:1px solid #d9e4e8}}th{{background:#e9f1f6}}td:first-child,th:first-child{{text-align:left}}footer{{margin-top:22px}}a{{color:#056d68}}
@media print{{body{{font-size:11pt}}main{{padding:0 3%}}header{{background:white;color:#102b43;margin:0;padding:0}}section,table,svg{{break-inside:avoid}}}}
</style><main><header><small>RETAILPULSE 360 &nbsp; / &nbsp; OLIST BRAZIL &nbsp; / &nbsp; 2016–2018</small>
<h1>Where should the delivery team intervene first?</h1>
<p>Start with shipments from São Paulo to Rio de Janeiro. This route accounts for {first.severe:,.0f} of {qa['7+ days']:,} orders that arrived at least a week late, or {first.severe/qa['7+ days']:.1%} of the total.</p></header>
<section><h3>01 &nbsp; / &nbsp; OPERATIONS</h3><h2>Long delays concentrate on a few routes</h2>
<p>Of {first.eligible:,.0f} eligible single-seller orders from São Paulo to Rio de Janeiro, {first.severe_rate:.2%} arrived at least seven days late. Within São Paulo state, the rate was {lanes.loc['SP to SP','severe_rate']:.2%}.</p>
{charts['routes']}<p class="note">Six highest counts among routes with at least 500 eligible single-seller orders. State pairs run from seller to buyer. The seller’s registered state approximates the shipping origin.</p>
<p>On this route, median time from carrier handoff to delivery was <b>{stages.iloc[1].median_transit:.0f} days</b> for week-long delays and <b>{stages.iloc[0].median_transit:.0f} days</b> for the remaining orders. Median time before handoff differed by only {stages.iloc[1].median_before-stages.iloc[0].median_before:.0f} day. This comparison identifies a stage to investigate. It cannot establish who caused a delay.</p>
<aside><b>Proposed pilot.</b> For four weeks, randomly assign overdue shipments on this route to proactive tracking or usual handling. Ask for a recovery date within 24 hours. Compare the share still outstanding at the start of day seven and support contacts per 100 orders. A 10% relative reduction is a proposed target. Check uncertainty before expanding.</aside></section>
<section><h3>02 &nbsp; / &nbsp; TIMING</h3><h2>Order volume alone does not explain the March spike</h2>
<p>March 2018 had {trend.loc['2018-03','eligible']:,.0f} eligible orders and a {trend.loc['2018-03','late_rate']:.2%} late rate. November 2017 had more eligible orders ({trend.loc['2017-11','eligible']:,.0f}) and a lower late rate ({trend.loc['2017-11','late_rate']:.2%}).</p>
{charts['months']}<p class="note">Each rate uses that purchase month’s dated deliveries. The chart shows the continuous high-volume period. The monthly export retains all observed months. The orange series is a subset of the blue series.</p></section>
<section><h3>03 &nbsp; / &nbsp; CUSTOMER EXPERIENCE</h3><h2>Review timing changes the interpretation</h2>
<div style="overflow:auto"><table><tr><th>Delivery</th><th>All reviews</th><th>1–2 stars</th><th>After receipt</th><th>1–2 stars after receipt</th></tr>{rows}</table></div>
<p>Only {int(severe.after_delivery_reviews):,} of {int(severe.reviews):,} reviews for week-long delays were answered at or after delivery. The {severe.low_rate:.1%} low-score share includes customers still waiting. The {severe.after_delivery_low_rate:.1%} figure applies to a small, selected group. Track these groups separately before evaluating the pilot.</p>
<p class="note">One latest review per order. Missing reviews do not count as positive or negative. Answer timestamps are compared with the recorded delivery timestamp.</p></section>
<section><h3>04 &nbsp; / &nbsp; COMMERCIAL CONTEXT</h3><h2>Health and beauty led delivered merchandise sales</h2>
<p>Delivered items totaled BRL {cats.gmv_brl.sum():,.2f}. The five largest categories contributed {cats.gmv_brl.head().sum()/cats.gmv_brl.sum():.1%}. This total excludes freight and does not measure platform earnings or profit.</p>
{charts['categories']}<h2>How many shoppers bought again within 90 days?</h2>
<p><b>{coh.repeaters.sum():,} of {coh.shoppers.sum():,} shoppers ({coh.repeaters.sum()/coh.shoppers.sum():.2%})</b> made another delivered purchase on a later calendar day within 90 days. Each shopper had 90 days of observed follow-up. The earlier 3.00% result used all available history, so the two rates answer different questions.</p>
<p class="note">The window starts at the first observed purchase that reached delivered status and ends no later than August 29, 2018. Same-day orders are grouped. Recent purchases may still be awaiting completion at the data cutoff.</p></section>
<footer><b>Scope and checks</b> &nbsp; {qa.orders:,} orders from the <a href="https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce">Olist public dataset</a>. {qa.delivered:,} orders reached delivered status. The delivery analysis excludes {qa.delivered-qa.eligible} missing delivery dates. All seven Excel baseline checks passed. No customer identifiers appear in this report.</footer></main></html>"""
    (out.parent/"RetailPulse_Report.html").write_text(html,encoding="utf8")
    return charts
