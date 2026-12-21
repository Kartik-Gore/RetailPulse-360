"""Create the machine-specific Orders partition for a new checkout."""
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parent / "sql" / "local" / "fact_orders.csv"
target = here / "RetailPulse.SemanticModel" / "definition" / "tables" / "Orders.tmdl"
if not source.is_file():
    raise SystemExit("Build the SQL export first using python sql/build.py")
text = (here / "Orders.tmdl.template").read_text(encoding="utf8")
assert text.count("__ORDERS_CSV__") == 1
expected = text.replace("__ORDERS_CSV__", str(source).replace('"','""'))
if target.exists() and target.read_text(encoding="utf8") != expected:
    raise SystemExit("Existing local edits found. Update FilePath manually to preserve them.")
if not target.exists():
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(expected, encoding="utf8")
print("Orders partition is ready.")

