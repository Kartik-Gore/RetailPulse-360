"""Build the RetailPulse SQLite mart, run the SQL and publish checked results."""
from pathlib import Path
from decimal import Decimal
import csv
import math
import sqlite3
import tempfile
import os

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
RESULT = ROOT / "results"
LOCAL = ROOT / "local"
PYTHON = ROOT.parent / "python" / "results"
FILES = ["orders", "customers", "products", "order_items", "order_payments",
         "order_reviews", "sellers", "translation"]
MONEY = {"payment_value","price","freight_value"}
INTS = {"order_item_id","review_score","payment_sequential","payment_installments"}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def load(db, name):
    filename = "product_category_name_translation.csv" if name=="translation" else f"olist_{name}_dataset.csv"
    with (DATA / filename).open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f)
        fields = next(rows)
        require(all(c.isidentifier() for c in fields), "Unexpected source column")
        schema = []
        for col in fields:
            suffix = "_cents" if col in MONEY else ""
            kind = "INTEGER" if col in MONEY | INTS else "TEXT"
            schema.append(f'"{col}{suffix}" {kind}')
        db.execute(f"CREATE TABLE {name} ({','.join(schema)}) STRICT")
        def records():
            for row in rows:
                require(len(row)==len(fields), f"Bad {name} record")
                yield tuple(None if not v.strip() else int(Decimal(v)*100) if col in MONEY
                            else v.strip() for col,v in zip(fields,row))
        db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' for _ in fields)})",records())
    print(name,db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0],flush=True)

def export(db, query, target):
    cur = db.execute(query)
    fields = [d[0] for d in cur.description]
    with target.open("w",encoding="utf-8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(cur)

def validate(db,folder):
    checks = []
    def check(label, actual, expected):
        require(actual == expected, f"{label}: {actual} vs {expected}")
        checks.append((label,actual,expected,"PASS"))
    def one(query):
        return db.execute(query).fetchone()[0]
    check("SQLite integrity",one("PRAGMA integrity_check"),"ok")
    check("Orders retained",one("SELECT COUNT(*) FROM fact_orders"),one("SELECT COUNT(*) FROM orders"))
    check("One row per order",one("SELECT COUNT(DISTINCT order_id) FROM fact_orders"),99441)
    check("No null shopper keys",one("SELECT COUNT(*) FROM fact_orders WHERE shopper_id IS NULL"),0)
    check("Line join coverage",one("SELECT COUNT(*) FROM v_lines"),one("SELECT COUNT(*) FROM order_items"))
    check("Payment total in cents",one("SELECT SUM(paid_cents) FROM fact_orders"),
          one("SELECT SUM(payment_value_cents) FROM order_payments"))
    check("Merchandise total in cents",one("SELECT SUM(goods_cents) FROM fact_orders"),
          one("SELECT SUM(price_cents) FROM order_items"))
    check("Delivered merchandise cents",one("SELECT SUM(goods_cents) FROM v_delivered"),1322149811)
    check("Delivered orders",one("SELECT COUNT(*) FROM v_delivered"),96478)
    check("Eligible deliveries",one("SELECT COUNT(*) FROM v_eligible"),96470)
    check("Late orders",one("SELECT COUNT(*) FROM v_eligible WHERE delay_days>0"),6534)
    check("Severe orders",one("SELECT COUNT(*) FROM v_eligible WHERE delay_days>=7"),3345)
    check("Delay days",one("SELECT SUM(delay_days) FROM v_eligible"),69392)
    check("Severe delay days",one("SELECT SUM(delay_days) FROM v_eligible WHERE delay_days>=7"),59416)
    check("Missing delivered dates",one("SELECT COUNT(*) FROM v_delivered WHERE receipt_day IS NULL"),8)
    check("Repeat shoppers",one("SELECT repeat_shoppers FROM rpt_01_repeat"),2801)
    check("Shoppers covered by segments",one("SELECT SUM(shoppers) FROM rpt_07_segments"),93358)
    check("90-day population",one("SELECT SUM(shoppers) FROM rpt_06_retention"),75387)
    check("90-day repeat shoppers",one("SELECT SUM(repeaters) FROM rpt_06_retention"),978)
    check("SP to RJ severe orders",one("SELECT SUM(severe) FROM rpt_11_route_trend"),761)
    check("No non-monotonic cohorts",one("SELECT COUNT(*) FROM rpt_06_retention WHERE repeat_30d>repeat_60d OR repeat_60d>repeaters"),0)
    check("No rates without eligible deliveries",one("SELECT COUNT(*) FROM rpt_04_monthly WHERE eligible=0 AND (late_rate IS NOT NULL OR severe_rate IS NOT NULL)"),0)
    def indexed(path,key):
        with path.open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f))
        by_key={r[key]:r for r in rows}
        require(len(rows)==len(by_key),"Duplicate result key")
        return by_key
    # Optional cross-engine validation. Reference checks above always run.
    pairs=[("04_monthly","monthly","month","month"),("05_category_mix","categories","category","category"),
           ("06_retention","cohorts_90d","cohort","purchased"),("08_routes","routes","route","route"),
           ("09_reviews","review_outcomes","delivery_group","delivery_group")]
    for sql,py,sk,pk in pairs:
        path=PYTHON/(py+".csv")
        if not path.exists():
            checks.append(("Python "+py,"","missing reference","SKIPPED"))
            continue
        current=indexed(folder/(sql+".csv"),sk)
        ref=indexed(path,pk)
        if sql=="04_monthly":
            current={k:r for k,r in current.items() if r["coverage"]!="no observations"}
        require(current.keys()==ref.keys(),f"Key mismatch: {sql}")
        count=0
        for k,r in ref.items():
            for field,expected in r.items():
                if field==pk:
                    continue
                actual=current[k][field]
                # Python's left join leaves no-match counts blank for the two sparse months.
                if sql=="04_monthly" and field=="eligible" and expected=="" and k in ("2018-09","2018-10"):
                    expected="0"
                require(actual==expected or (actual and expected and math.isclose(
                    float(actual),float(expected),rel_tol=1e-10,abs_tol=1e-10)),
                    f"Mismatch: {k} {field} {actual} vs {expected}")
                count+=1
        check("Matched Python values: "+py,count,len(ref)*(len(next(iter(ref.values())))-1))
    with (folder/"validation.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["check","actual","expected","status"])
        writer.writerows(checks)
    print(sum(x[3]=="PASS" for x in checks),"checks passed;",sum(x[3]=="SKIPPED" for x in checks),"skipped.")

def build():
    require(sqlite3.sqlite_version_info >= (3,37,0),"SQLite 3.37 or newer required")
    LOCAL.mkdir(exist_ok=True)
    RESULT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=LOCAL) as tmp:
        folder=Path(tmp)
        path=folder/"retailpulse_analytics.sqlite"
        db=sqlite3.connect(path)
        try:
            db.execute("PRAGMA temp_store=MEMORY")
            with db:
                for name in FILES:
                    load(db,name)
            db.executescript((ROOT/"02_model.sql").read_text(encoding="utf-8-sig"))
            for file in sorted(ROOT.glob("[0-9][0-9]_*.sql")):
                if file.name=="02_model.sql":
                    continue
                require(file.stem.isidentifier() or ("rpt_"+file.stem).isidentifier(),"Bad filename")
                view="rpt_"+file.stem
                db.execute(f"CREATE VIEW {view} AS "+file.read_text(encoding="utf-8-sig"))
                export(db,"SELECT * FROM "+view,folder/(file.stem+".csv"))
            validate(db,folder)
            export(db,"SELECT * FROM fact_orders ORDER BY order_id",folder/"fact_orders.csv")
            db.commit()
        finally:
            db.close()
        for file in folder.iterdir():
            dest=LOCAL if file.name in ("retailpulse_analytics.sqlite","fact_orders.csv","10_seller_screen.csv") else RESULT
            os.replace(file,dest/file.name)
    print("Ready:",LOCAL/"retailpulse_analytics.sqlite")

if __name__=="__main__":
    build()
