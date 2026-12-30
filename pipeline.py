"""Validate activity records, calculate emissions, and publish review outputs."""
from pathlib import Path
import json
import math
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"

def unique_key(frame, key):
    if frame[key].eq("").any() or frame[key].duplicated().any():
        raise ValueError(f"{key} must be populated and unique in reference data")

def calculate(activity, factors, evidence):
    unique_key(factors, "factor_id")
    unique_key(evidence, "evidence_id")
    factors = factors.copy()
    factors["kg_per_unit"] = pd.to_numeric(factors["kg_per_unit"], errors="raise")
    if not factors["kg_per_unit"].map(lambda x: math.isfinite(x) and x >= 0).all():
        raise ValueError("Factors must be finite and nonnegative")
    if not factors["scope"].isin(["Scope 1", "Scope 2", "Scope 3"]).all():
        raise ValueError("Unsupported scope in factor register")
    d = activity.merge(factors, on="factor_id", how="left", suffixes=("", "_factor"), validate="many_to_one")
    d = d.merge(evidence, on="evidence_id", how="left", validate="many_to_one")
    qty = pd.to_numeric(d["quantity"], errors="coerce")
    duplicate = d["record_id"].duplicated(keep=False)
    checks = [
        ("Missing record ID", d["record_id"].eq("")),
        ("Duplicate record ID", duplicate),
        ("Unknown factor", d["scope"].isna()),
        ("Unit mismatch", d["scope"].notna() & d["unit"].ne(d["unit_factor"])),
        ("Activity mismatch", d["scope"].notna() & d["activity"].ne(d["activity_factor"])),
        ("Invalid quantity", qty.isna() | ~qty.map(math.isfinite) | qty.lt(0)),
        ("Invalid month", ~d["month"].str.fullmatch(r"2025-(0[1-9]|1[0-2])")),
        ("Missing site", d["site"].eq("")),
    ]
    d["issues"] = ["; ".join(label for label, mask in checks if mask.iloc[i]) for i in range(len(d))]
    d["status"] = "Accepted"
    d.loc[d["evidence_id"].eq("") | d["review_state"].ne("Reviewed"), "status"] = "Provisional"
    d.loc[d["issues"].ne(""), "status"] = "Quarantined"
    d.loc[d["status"].eq("Provisional"), "issues"] = "Evidence missing or pending review"
    d["emissions_t"] = (qty * d["kg_per_unit"] / 1000).where(d["status"].ne("Quarantined"))
    return d

def main():
    OUT.mkdir(exist_ok=True)
    read = lambda name: pd.read_csv(DATA / name, keep_default_na=False, dtype=str)
    activity, factors, evidence = read("activity.csv"), read("factors.csv"), read("evidence.csv")
    detail = calculate(activity, factors, evidence)
    detail.to_csv(OUT / "inventory_detail.csv", index=False)
    detail.loc[detail["status"].ne("Accepted")].to_csv(OUT / "review_queue.csv", index=False)
    valid = detail.loc[detail["status"].ne("Quarantined")].copy()
    scope = valid.groupby(["scope", "status"], as_index=False)["emissions_t"].sum()
    monthly = valid.groupby(["month", "scope"], as_index=False)["emissions_t"].sum()
    suppliers = (valid.loc[valid["scope"].eq("Scope 3")]
                 .groupby("supplier", as_index=False)["emissions_t"].sum()
                 .sort_values("emissions_t", ascending=False))
    for name, frame in [("scope_summary", scope), ("monthly_summary", monthly), ("supplier_summary", suppliers)]:
        frame.to_csv(OUT / f"{name}.csv", index=False)
    with sqlite3.connect(OUT / "inventory.db") as conn:
        for name, frame in [("activity", activity), ("factors", factors), ("evidence", evidence), ("inventory", detail)]:
            frame.to_sql(name, conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_inventory_scope ON inventory(scope)")
        for query in (ROOT / "analysis.sql").read_text(encoding="utf-8").split(";"):
            if query.strip():
                print(pd.read_sql_query(query, conn).to_string(index=False), "\n")
    payload = {
        "rows": len(detail),
        "status_counts": detail["status"].value_counts().to_dict(),
        "scope": json.loads(scope.to_json(orient="records")),
        "monthly": json.loads(monthly.to_json(orient="records")),
        "suppliers": json.loads(suppliers.to_json(orient="records")),
        "issues": json.loads(detail.loc[detail["status"].ne("Accepted"),
            ["record_id", "site", "status", "issues"]].to_json(orient="records")),
    }
    template = (ROOT / "dashboard_template.html").read_text(encoding="utf-8")
    (OUT / "dashboard.html").write_text(template.replace("__DATA__", json.dumps(payload).replace("<", "\\u003c")), encoding="utf-8")
    print(f"Published {len(detail)} rows to {OUT}")

if __name__ == "__main__":
    main()
