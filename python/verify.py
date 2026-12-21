"""Independent standard-library checks for the saved Olist outputs."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

here = Path(__file__).resolve().parent
out = here / "results"

def rows(name):
    with (out / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))

with gzip.open(out / "orders_clean.csv.gz", "rt", encoding="utf8", newline="") as f:
    orders = {r["order_id"]:r for r in csv.DictReader(f)}
assert len(orders)==99441
days = defaultdict(set)
lanes = Counter()
scores = Counter()
value = 0
for r in orders.values():
    if r["order_status"]!="delivered":
        assert not r["delay_days"]
        continue
    days[r["customer_unique_id"]].add(date.fromisoformat(r["purchased"]))
    value += int(float(r["goods_cents"]))
    if not r["received"]:
        continue
    delay = max(0,(date.fromisoformat(r["received"])-date.fromisoformat(r["promised"])).days)
    assert delay==float(r["delay_days"])
    if delay>=7 and float(r["seller_count"])==1:
        lanes[r["seller_state"]+" to "+r["customer_state"]]+=1
assert lanes.most_common(1)==[("SP to RJ",761)]
assert value==1322149811
cutoff = max(max(seq) for seq in days.values())
eligible = [sorted(seq) for seq in days.values() if (cutoff-min(seq)).days>=90]
assert len(eligible)==75387 and sum(len(seq)>1 and (seq[1]-seq[0]).days<=90 for seq in eligible)==978
def source(name):
    with (here.parent/"data"/("olist_"+name+"_dataset.csv")).open(encoding="utf-8-sig",newline="") as f:
        yield from csv.DictReader(f)
latest = {}
for r in source("order_reviews"):
    key = r["order_id"]
    latest[key] = max(latest.get(key,()),(r["review_answer_timestamp"],r["review_id"],int(r["review_score"])))
for r in source("orders"):
    key = r["order_id"]
    if orders[key]["delivery_group"]=="7+ days late" and key in latest:
        time,_,score = latest[key]
        scores["all"]+=1
        scores["low"]+=int(score<=2)
        if time>=r["order_delivered_customer_date"]:
            scores["after"]+=1
            scores["after_low"]+=int(score<=2)
assert scores==dict(all=3252,low=2551,after=125,after_low=30)
assert len(rows("excel_checks.csv"))==7 and all(r["match"]=="True" for r in rows("excel_checks.csv"))
html=(here/"RetailPulse_Report.html").read_text(encoding="utf8")
for key in ["months","categories","routes"]:
    svg=(out/(key+".svg")).read_text(encoding="utf8")
    ElementTree.fromstring(svg)
    assert svg in html
assert html.count("<svg")==3 and "nan%" not in html
book=json.loads((here/"RetailPulse.ipynb").read_text(encoding="utf8"))
for cell in book["cells"]:
    if cell["cell_type"]=="code":
        compile("".join(cell["source"]),"<notebook>","exec")
        assert cell["outputs"] and cell["outputs"][0]["output_type"]!="error"
print("PASS: order IDs, delivery dates, top route, GMV, 90-day returns, reviews, Excel checks, figures and notebook.")
