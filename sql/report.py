"""Generate the offline briefing from verified SQL exports."""
from pathlib import Path
import csv
from html import escape

root=Path(__file__).resolve().parent
def read(name):
    with (root/"results"/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))
def source(name):
    return '<details><summary>Read the SQL</summary><pre>'+escape((root/(name+".sql")).read_text(encoding="utf-8-sig"))+'</pre></details>'
lanes=read("11_route_trend")
monthly=[x for x in lanes if "2017-09"<=x["month"]<="2018-08"]
by_month={r["month"]:r for r in lanes}
march,april=by_month["2018-03"],by_month["2018-04"]
late=sum(int(x["severe"]) for x in lanes)
peak=sum(int(x["severe"]) for x in lanes if int(x["severity_volume_rank"])<=3)
ret=read("06_retention")
people=sum(int(r["shoppers"]) for r in ret)
mix=read("05_category_mix")
top=[r for r in mix if r["in_first_80pct"]=="1"]
segments=read("07_segments")
single=next(r for r in segments if r["segment"]=="High spend single")
checks=read("validation")
def bar(label,value,maxvalue,caption,highlight=False):
    return f'<div class="row"><span>{escape(label)}</span><div class="rail"><div class="{"orange" if highlight else "blue"}" style="width:{100*value/maxvalue:.3f}%"></div></div><b>{caption}</b></div>'
bars="".join(bar(r["month"],float(r["severe_rate"]),.4,
    f'{float(r["severe_rate"]):.1%} &nbsp; ({r["severe"]}/{r["eligible"]})',r["month"]=="2018-03") for r in monthly)
returns=""
for day,key in [(30,"repeat_30d"),(60,"repeat_60d"),(90,"repeaters")]:
    n=sum(int(r[key]) for r in ret)
    returns+=bar(f"Day {day}",n/people,.015,f"{n:,} &nbsp; ({n/people:.2%})")
def table(rows):
    return "".join(f'<tr><td>{escape(x["segment"])}</td><td>{int(x["shoppers"]):,}</td><td>{float(x["gmv_brl"]):,.0f}</td><td>{float(x["gmv_share"]):.1%}</td></tr>' for x in rows)
html=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>RetailPulse 360 | SQL findings</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#eef3f6;color:#18334a;font:16px/1.55 'Segoe UI',Arial,sans-serif}}
main{{max-width:910px;background:white;margin:auto}}header,section,footer{{padding:28px 6%}}header{{background:#102b43;color:white;border-bottom:5px solid #21b8a2}}
small,h3{{font-size:12px;letter-spacing:1.8px;font-weight:700;color:#04756b}}small{{color:#87e6d2}}
h1{{font-size:clamp(27px,4vw,39px);line-height:1.15;margin:18px 0}}h2{{font-size:23px;margin:6px 0}}h3{{margin:0}}section{{border-bottom:1px solid #d4dfe7}}
.row{{display:grid;grid-template-columns:74px auto 146px;align-items:center;gap:10px;font-size:14px;font-variant-numeric:tabular-nums;padding:3px 0}}
.row b,td,th{{text-align:right}}.rail{{background:#edf3f7}}.blue,.orange{{background:#25639e;height:13px}}.orange{{background:#c45126}}
aside{{margin:18px 0;border-left:4px solid #128777;padding:12px 18px;background:#eaf7f5}}footer,.note{{font-size:14px;color:#475d70}}
summary{{cursor:pointer;color:#14558b;font-weight:600}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#132f46;color:#ebf4fa;padding:18px;font-size:13px}}
table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{padding:9px 5px;border-bottom:1px solid #d6e1e9}}td:first-child,th:first-child{{text-align:left}}th{{background:#edf3f7}}
@media(max-width:540px){{.row{{grid-template-columns:55px auto 110px;font-size:12px}}td,th{{font-size:12px}}}}
@media print{{details{{display:none}}section{{break-inside:avoid}}body{{font-size:11pt}}.rail,.blue,.orange{{print-color-adjust:exact}}}}
</style><main><header><small>RETAILPULSE 360 &nbsp; / &nbsp; SQL ANALYSIS &nbsp; / &nbsp; OLIST BRAZIL</small>
<h1>Three purchase months account for {peak/late:.1%} of long delays on the São Paulo–Rio route</h1>
<p>November 2017, February 2018 and March 2018 contributed {peak} of {late} single-seller deliveries that arrived at least a week late. Review those periods before changing policy across the entire network.</p></header>
<section><h3>01 &nbsp; / &nbsp; DELIVERY OPERATIONS</h3><h2>Similar order volume, very different outcomes</h2>
<p>The week-long delay rate fell from {float(march["severe_rate"]):.2%} in March 2018 to {float(april["severe_rate"]):.2%} in April. The number of eligible orders fell by just {int(march["eligible"])-int(april["eligible"])}.</p>
<p class="note">Purchase month · Share arriving at least seven days late (orders / eligible orders). Bars use a common 0–40% scale.</p>{bars}
<aside><b>Investigate the change.</b> Compare dispatch times, actual transit times and promised windows for the same sellers in March and April. The records do not identify the carrier or establish what caused the drop.</aside>
<p class="note">The chart shows the last 12 months with regular delivery volume. The headline uses all available months. The seller’s registered state approximates the shipping origin. Only delivered orders with dates and exactly one seller qualify.</p>{source("11_route_trend")}</section>
<section><h3>02 &nbsp; / &nbsp; CUSTOMER RETENTION</h3><h2>How quickly did shoppers return?</h2>
<p>Of {people:,} shoppers with a full 90 days of follow-up, the following numbers made another delivered purchase on a later calendar day.</p>{returns}
<p class="note">Cumulative counts use the same shoppers at each horizon. Bars use a 0–1.5% scale. The first observed purchase may differ from a shopper’s first ever purchase.</p>{source("06_retention")}</section>
<section><h3>03 &nbsp; / &nbsp; MERCHANDISE VALUE</h3><h2>One-time buyers account for substantial sales</h2>
<p>{int(single["shoppers"]):,} shoppers with one delivered order and spending at or above the 90th percentile accounted for {float(single["gmv_share"]):.1%} of delivered merchandise value. Test a follow-up offer against a randomized holdout before estimating any sales lift.</p>
<table><tr><th>Segment</th><th>Shoppers</th><th>Value (BRL)</th><th>Share</th></tr>{table(segments)}</table>
<p class="note">Recent means within 90 days of the last delivered purchase date. High spend takes priority over recency for single purchases. Observed inactivity cannot establish churn.</p>
<p>Across all shoppers, {len(top)} of {len(mix)} categories accounted for {float(top[-1]["cumulative_share"]):.1%} of delivered item value. This excludes freight and does not measure profit.</p>
{source("07_segments")}{source("05_category_mix")}</section>
<footer>Source · Olist public orders, September 2016 to October 2018. SQLite results from eight source tables. {sum(x["status"]=="PASS" for x in checks)} checks passed and {sum(x["status"]=="SKIPPED" for x in checks)} were skipped. Expand each section’s SQL to inspect the calculation.</footer></main></html>"""
(root/"SQL_Report.html").write_text(html,encoding="utf8")
