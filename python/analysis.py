# %% 01 | Read the data and identify the unit of analysis
# Each final record represents one order. Preserve original IDs, blanks and timestamps.
from pathlib import Path
import pandas as pd
import numpy as np

here = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
if not (here.parent / "data").exists():
    here = here / "python"
data = here.parent / "data"
out = here / "results"
out.mkdir(exist_ok=True)

def read(name):
    return pd.read_csv(data / f"olist_{name}_dataset.csv", encoding="utf-8-sig",
                       dtype={"customer_zip_code_prefix": "string", "seller_zip_code_prefix": "string"})

orders, customers, items, payments, reviews, sellers = map(
    read, ["orders", "customers", "order_items", "order_payments", "order_reviews", "sellers"])
products = read("products")
translations = pd.read_csv(data / "product_category_name_translation.csv", encoding="utf-8-sig")
sources = dict(orders=orders, customers=customers, items=items, payments=payments,
               reviews=reviews, sellers=sellers, products=products, translations=translations)
audit = []
for name, frame in sources.items():
    print(f"{name:14} {len(frame):>10,} rows")
    for col in frame:
        audit.append([name, col, len(frame), frame[col].isna().sum(), frame[col].nunique()])
pd.DataFrame(audit, columns=["table","field","rows","missing","distinct"]).to_csv(out/"field_audit.csv", index=False)
for frame, key in [(orders,["order_id"]), (customers,["customer_id"]), (items,["order_id","order_item_id"]),
                   (payments,["order_id","payment_sequential"]), (products,["product_id"]),
                   (sellers,["seller_id"]), (translations,["product_category_name"])]:
    assert not frame[key].isna().any().any() and not frame.duplicated(key).any(), key
for frame in (items, payments, reviews):
    assert frame.order_id.isin(orders.order_id).all()
for col in orders.columns[3:]:
    orders[col] = pd.to_datetime(orders[col], errors="raise")
orders.order_status = orders.order_status.str.strip().str.lower()
print(orders.isna().sum().to_string())

# %% 02 | Join without multiplying order totals
# Aggregate one-to-many tables separately. Use cents for currency and one latest answer per order.
lines = items.merge(sellers[["seller_id","seller_state"]], on="seller_id", validate="m:1")
lines = lines.merge(products[["product_id","product_category_name"]], on="product_id", validate="m:1")
lines = lines.merge(translations, on="product_category_name", how="left", validate="m:1")
assert len(lines) == len(items)
lines["category"] = lines.product_category_name_english.fillna("untranslated_or_missing")
lines["goods"] = (lines.price * 100).round().astype("int64")
lines["shipping"] = (lines.freight_value * 100).round().astype("int64")
basket = lines.groupby("order_id").agg(goods=("goods","sum"), freight=("shipping","sum"),
    item_count=("order_item_id","size"), seller_count=("seller_id","nunique"),
    seller_state=("seller_state","first"), origin_count=("seller_state","nunique"))
basket.loc[basket.origin_count > 1, "seller_state"] = "MULTI"
paid = (payments.payment_value * 100).round().astype("int64").groupby(payments.order_id).sum()
reviews["review_answer_timestamp"] = pd.to_datetime(reviews.review_answer_timestamp)
assert reviews.review_score.between(1,5).all()
latest = reviews.sort_values(["review_answer_timestamp","review_id"],kind="stable").drop_duplicates("order_id",keep="last")
o = orders.merge(customers[["customer_id","customer_unique_id","customer_state"]], on="customer_id", validate="1:1")
o = o.join(basket, on="order_id").join(paid.rename("paid"), on="order_id")
o = o.merge(latest[["order_id","review_score","review_answer_timestamp"]], how="left", on="order_id", validate="1:1")
assert len(o) == len(orders) and o.order_id.is_unique
assert o.goods.sum() == lines.goods.sum() and o.paid.sum() == paid.sum()
o["payment_gap_cents"] = o.paid - o.goods - o.freight
print("Rows after joins:", len(o), "| Additional review rows:", len(reviews)-len(latest))
print("No items / payments / reviews:", o[["goods","paid","review_score"]].isna().sum().to_dict())
print("Payment differs from goods plus freight by over BRL 0.01:", (o.payment_gap_cents.abs()>1).sum())

# %% 03 | Reconcile delivery metrics to Excel
# Use calendar dates to avoid counting deliveries later on the promised day as late.
o["purchased"] = o.order_purchase_timestamp.dt.normalize()
o["received"] = o.order_delivered_customer_date.dt.normalize()
o["promised"] = o.order_estimated_delivery_date.dt.normalize()
o["handoff"] = o.order_delivered_carrier_date.dt.normalize()
o["month"] = o.purchased.dt.strftime("%Y-%m")
done = o.order_status.eq("delivered")
valid = done & o.received.notna() & o.promised.notna()
o["delivery_days"] = (o.received-o.purchased).dt.days.where(valid)
o["delay_days"] = (o.received-o.promised).dt.days.clip(lower=0).where(valid)
o["delivery_group"] = np.select([~done, ~valid, o.delay_days.eq(0), o.delay_days.lt(7)],
    ["Not delivered","Missing date","On time","1-6 days late"], default="7+ days late")
o["late"] = o.delay_days.gt(0).where(valid).astype("boolean")
o["severe"] = o.delay_days.ge(7).where(valid).astype("boolean")
o["low_score"] = o.review_score.le(2).where(o.review_score.notna()).astype("boolean")
d = o.loc[valid].copy()
base = o.loc[done].copy()
checks = {"orders":(len(o),99441), "delivered":(len(base),96478), "eligible":(len(d),96470),
          "late":(d.late.sum(),6534), "7+ days":(d.severe.sum(),3345),
          "delay days":(d.delay_days.sum(),69392), "7+ delay days":(d.loc[d.severe,"delay_days"].sum(),59416)}
qa = pd.DataFrame(checks,index=["python","excel"]).T.astype(int)
qa["match"] = qa.python.eq(qa.excel)
qa.to_csv(out/"excel_checks.csv")
print(qa.to_string())
assert qa.match.all(), "Review the input version against the Excel baseline before reporting."
o.groupby("order_status").agg(orders=("order_id","size"),dated=("received","count")).assign(
    missing=lambda x:x.orders-x.dated).to_csv(out/"missing_dates.csv")

# %% 04 | Compare volume, merchandise value and punctuality
# Delivered merchandise value excludes freight. Platform earnings, costs and refunds are unavailable.
monthly = o.groupby("month").size().rename("orders").to_frame()
monthly["delivered_gmv_brl"] = base.groupby("month").goods.sum()/100
monthly = monthly.join(d.groupby("month").agg(eligible=("order_id","size"),late_rate=("late","mean"),
    severe_rate=("severe","mean"), mean_days=("delivery_days","mean")))
monthly.to_csv(out/"monthly.csv")
cat = lines[lines.order_id.isin(base.order_id)].groupby("category").agg(
    orders=("order_id","nunique"),items=("goods","size"),gmv_brl=("goods","sum"))
cat.gmv_brl /= 100
cat = cat.sort_values("gmv_brl",ascending=False)
assert round(cat.gmv_brl.sum()*100)==base.goods.sum()
cat.to_csv(out/"categories.csv")
print(f"Delivered merchandise value: BRL {cat.gmv_brl.sum():,.2f}")
print(cat.head().to_string())
print(monthly.loc[["2017-11","2018-03","2018-08"]].round(4).to_string())

# %% 05 | Quantify customer experience and check review timing
# Classify one or two stars as a low score. Exclude missing scores from the rate denominator.
groups = ["On time","1-6 days late","7+ days late"]
def review_summary(frame):
    return frame.groupby("delivery_group").agg(orders=("order_id","size"), reviews=("review_score","count"),
        mean_score=("review_score","mean"), low_scores=("low_score","sum"), low_rate=("low_score","mean")).reindex(groups)
scores = review_summary(d)
scores["coverage"] = scores.reviews/scores.orders
after = review_summary(d[d.review_answer_timestamp >= d.order_delivered_customer_date])
scores["after_delivery_reviews"] = after.reviews
scores["after_delivery_low_rate"] = after.low_rate
scores.to_csv(out/"review_outcomes.csv")
print(scores.round(4).to_string())

# %% 06 | Identify routes with many long delays and separate handoff from transit
# Use one seller per order for attribution. Flag impossible sequences instead of changing dates.
routes = d[d.seller_count.eq(1)].copy()
routes["route"] = routes.seller_state + " to " + routes.customer_state
routes["before_days"] = (routes.handoff-routes.purchased).dt.days
routes["transit_days"] = (routes.received-routes.handoff).dt.days
ordered = routes.before_days.ge(0) & routes.transit_days.ge(0)
routes.loc[~ordered,["before_days","transit_days"]] = np.nan
lanes = routes.groupby("route").agg(eligible=("order_id","size"), severe=("severe","sum"),
    severe_rate=("severe","mean"), late_rate=("late","mean"),delay_days=("delay_days","sum"))
lanes = lanes.sort_values(["severe","eligible"],ascending=False)
lanes.to_csv(out/"routes.csv")
focus = lanes[lanes.eligible>=500].head(6)
route = focus.index[0]
stages = routes[routes.route.eq(route) & ordered].groupby("severe").agg(
    orders=("order_id","size"),median_before=("before_days","median"),median_transit=("transit_days","median"))
stages.to_csv(out/"priority_route.csv")
print("Single-seller orders:",len(routes),"| Missing or inconsistent handoffs:",(~ordered).sum())
print(focus.round(4).to_string())
print(route, stages.to_string())

# %% 07 | Estimate observed 90-day repurchase with equal follow-up
# Start from the first observed delivered purchase. Require a strictly later calendar day.
# August 29 is the final delivered purchase date. Run a July cutoff to test end-of-sample sensitivity.
def repurchase(cutoff):
    days = base.loc[base.purchased.le(cutoff),["customer_unique_id","purchased"]].drop_duplicates()
    days = days.sort_values(["customer_unique_id","purchased"])
    days["next_day"] = days.groupby("customer_unique_id").purchased.shift(-1)
    first = days.drop_duplicates("customer_unique_id").copy()
    first = first[first.purchased <= cutoff-pd.Timedelta(days=90)].copy()
    first["repeat90"] = (first.next_day-first.purchased).dt.days.between(1,90)
    return first.groupby(first.purchased.dt.strftime("%Y-%m")).agg(
        shoppers=("repeat90","size"),repeaters=("repeat90","sum"),rate=("repeat90","mean"))
cohorts = repurchase(base.purchased.max())
cohorts.to_csv(out/"cohorts_90d.csv")
sensitivity = repurchase(pd.Timestamp("2018-07-31"))
for period,table in [("Full window",cohorts),("July cutoff",sensitivity)]:
    print(f"{period}: {table.repeaters.sum():,} / {table.shoppers.sum():,} = {table.repeaters.sum()/table.shoppers.sum():.2%}")
print(cohorts.tail().round(4).to_string())

# %% 08 | Export the clean order table and report
# Keep the row-level export local. Do not publish customer-level files.
keep = ["order_id","customer_unique_id","order_status","customer_state","seller_state","month","purchased",
        "handoff","received","promised","item_count","seller_count","goods","freight","paid","payment_gap_cents",
        "delivery_days","delay_days","delivery_group","review_score"]
o[keep].rename(columns={k:k+"_cents" for k in ["goods","freight","paid"]}).to_csv(out/"orders_clean.csv.gz",index=False,compression={"method":"gzip","mtime":0})
import sys
sys.path.insert(0,str(here))
from report import build
charts = build(out)
print("Report ready: RetailPulse_Report.html")
