"""Explore saved SQL reports using a read-only connection."""
from pathlib import Path
import sqlite3
import sys

def explore():
    path=Path(__file__).resolve().parent/"local"/"retailpulse_analytics.sqlite"
    with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as db:
        names=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='view' AND name GLOB 'rpt_*' ORDER BY name")]
        while True:
            print("\nRetailPulse 360 | SQL reports\n")
            for name in names:
                print(name[4:].replace("_"," "))
            choice=sys.argv[1] if len(sys.argv)>1 else input("\nReport number or Q to exit: ").strip()
            if choice.lower()=="q":
                return
            name=next((n for n in names if n[4:6]==choice.zfill(2)),None)
            if not name:
                print("Enter a listed number.")
                if len(sys.argv)>1:
                    return
                continue
            cur=db.execute("SELECT * FROM "+name+" LIMIT 15")
            print("\n"+name[4:].replace("_"," ").upper()+" | First 15 rows at most")
            for row in cur:
                pairs=[]
                for (field,*_),v in zip(cur.description,row):
                    if v is None:
                        val="n/a"
                    elif isinstance(v,float) and (field.endswith(("rate","share","coverage","growth"))):
                        val=f"{v:.2%}"
                    elif isinstance(v,float):
                        val=f"{v:,.2f}"
                    else:
                        val=str(v)
                    pairs.append(field+"="+val)
                print("   ".join(pairs))
            if len(sys.argv)>1:
                return

if __name__=="__main__":
    explore()
