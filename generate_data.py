"""Generate the deterministic, fictional training dataset."""
from pathlib import Path
import csv
import random

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
rng = random.Random(42)

def write(name, fields, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

factor_specs = [
    ("DIESEL", "Fleet diesel", "L", 2.68, "Scope 1"),
    ("GAS", "Gas heating", "kWh", 0.18, "Scope 1"),
    ("GRID_N", "Grid electricity", "kWh", 0.42, "Scope 2"),
    ("GRID_W", "Grid electricity", "kWh", 0.21, "Scope 2"),
    ("GRID_S", "Grid electricity", "kWh", 0.56, "Scope 2"),
    ("STEEL", "Purchased steel", "kg", 1.90, "Scope 3"),
    ("PACK", "Purchased packaging", "kg", 0.75, "Scope 3"),
    ("PARTS", "Purchased electronics", "kg", 4.20, "Scope 3"),
    ("TEXT", "Purchased textiles", "kg", 2.60, "Scope 3"),
]
factors = [
    dict(factor_id=i, activity=a, unit=u, kg_per_unit=v, scope=s,
         vintage=2025, source="Illustrative training factor")
    for i,a,u,v,s in factor_specs
]
write("factors.csv", list(factors[0]), factors)
sites = [("North", "GRID_N", 1.0), ("West", "GRID_W", 0.8), ("South", "GRID_S", 1.2)]
goods = [
    ("Aster Metals", "Purchased steel", "STEEL", 24000),
    ("Cobalt Steel", "Purchased steel", "STEEL", 15000),
    ("Harbor Cartons", "Purchased packaging", "PACK", 8500),
    ("Maple Packaging", "Purchased packaging", "PACK", 6000),
    ("Iris Circuits", "Purchased electronics", "PARTS", 3500),
    ("Nova Components", "Purchased electronics", "PARTS", 2600),
    ("Lumen Fibers", "Purchased textiles", "TEXT", 4200),
    ("Grove Textiles", "Purchased textiles", "TEXT", 3300),
]
rows, evidence = [], []
for month in range(1, 13):
    for site, grid, scale in sites:
        items = [
            ("Internal", "Fleet diesel", "DIESEL", "L", 11000),
            ("Internal", "Gas heating", "GAS", "kWh", 16000 + abs(6-month)*1300),
            ("Utility", "Grid electricity", grid, "kWh", 48000),
        ]
        for index in range(4):
            supplier, activity, factor, qty = goods[(index*2 + (month+sites.index((site,grid,scale)))%2)]
            items.append((supplier, activity, factor, "kg", qty))
        for supplier, activity, factor, unit, base in items:
            n = len(rows)+1
            eid = f"EV-{n:04d}"
            quantity = round(base*scale*rng.uniform(0.88, 1.12))
            evidence.append(dict(evidence_id=eid, review_state="Pending" if n%19 == 0 else "Reviewed",
                                 document_type="Purchase record" if activity.startswith("Purchased") else "Meter or fuel record"))
            row = dict(record_id=f"ACT-{n:04d}", month=f"2025-{month:02d}", site=site,
                       activity=activity, supplier=supplier, quantity=quantity, unit=unit,
                       factor_id=factor, evidence_id=eid if n%37 else "")
            if n%61 == 0: row["unit"] = "tonnes"
            if n%83 == 0: row["quantity"] = -quantity
            if n%97 == 0: row["factor_id"] = "UNKNOWN"
            rows.append(row)
rows.extend([rows[126].copy(), rows[253 % 252].copy()])
write("activity.csv", list(rows[0]), rows)
write("evidence.csv", list(evidence[0]), evidence)
print(f"Generated {len(rows)} activity rows and {len(factors)} illustrative factors.")
