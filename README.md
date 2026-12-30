# Corporate Carbon Inventory & MRV Review

A reproducible portfolio case study for carbon analytics, ESG and supply chain analysis. The scenario is a fictional manufacturer with three sites and eight purchased-goods suppliers in 2025.

## Business question

Which sources and suppliers drive the calculated footprint, and which records need review before the inventory can be used?

## Deliverables

| File | Purpose |
|---|---|
| `results/dashboard.html` | Interactive, offline dashboard with a filterable review queue |
| `Carbon_Inventory.xlsx` | Excel overview, formula-based emissions ledger and factor register |
| `PORTFOLIO_BRIEF.md` | Recruiter-facing findings and recommendations |
| `pipeline.py` | Pandas validation, calculations, aggregation and publishing |
| `analysis.sql` | SQLite queries for scope totals, suppliers and review workload |
| `test_pipeline.py` | Nine automated tests of calculation and validation rules |
| `data/` | Synthetic activity, factor and evidence registers |
| `results/` | Calculated ledger, review queue, summaries and SQLite database |
| `generate_data.py` | Deterministic generator for the original training data |

## Reproduce

Use Python 3.10 or newer. From the extracted project folder, run

```text
python -m pip install -r requirements.txt
python -m unittest -v
python pipeline.py
```

Open `results/dashboard.html` in a browser. It works offline. The pipeline also runs the SQL queries against `results/inventory.db` and prints their results.

The supplied CSVs are ready to use. Running `python generate_data.py` recreates them and overwrites edits, so use a copy if experimenting. Rerun the pipeline after changing inputs. The Excel file is a presentation snapshot of the original pipeline output. Its status and factor columns do not refresh from CSV automatically.

## Method and boundary

- The example uses an operational-control boundary for three fictional manufacturing sites.
- Scope 1 includes owned fleet diesel and gas heating. Scope 2 includes purchased grid electricity using illustrative location-based factors. Scope 3 includes purchased goods only. Other Scope 3 categories and market-based Scope 2 are outside the exercise.
- Each row is a monthly activity. Emissions in tCO₂e equal quantity × kg CO₂e per activity unit ÷ 1,000. Factors are synthetic, fixed to the 2025 exercise and matched by ID, activity and unit.
- The generator deliberately introduces duplicates, missing or pending evidence, incorrect units, negative quantities and unknown factors. All copies of duplicate IDs are quarantined.
- **Accepted** means the synthetic evidence register says Reviewed. **Provisional** means evidence is missing, unknown or pending. **Quarantined** means a structural or calculation check failed. Provisional records remain in calculated totals and are shown separately. Quarantined records are excluded.
- The evidence register contains references and review states, not actual invoices or independent verification. No emissions reductions, credits, offsets or issuance are calculated.

## Quality and traceability

The ledger retains record IDs, factor IDs, evidence IDs, status and issue reasons. The review queue contains every non-accepted row. Reference keys must be unique. Tests cover unit conversion, missing evidence, duplicates, invalid units, unknown factors, negative quantities, invalid periods and zero activity.

For a real deployment, replace illustrative factors with approved, dated sources and record geography, methodology and uncertainty. Obtain source documents, verify organizational boundaries and reconcile activity totals to independent records. Investigate missing and quarantined rows before reporting. A reviewed flag alone does not establish assurance.

## Suggested study sequence

1. Read the brief and inspect the dashboard. Explain why calculated and accepted totals differ.
2. Trace one record from `data/activity.csv` through `data/factors.csv` into `results/inventory_detail.csv`.
3. Read `calculate()` in Python. Change a unit in a copy of the activity file and rerun the tests and pipeline.
4. Read the three SQL queries. Modify the supplier query to group by site as well.
5. Inspect Excel formulas in Inventory and Overview. Rebuild the scope chart in Power BI using `results/inventory_detail.csv`, filtering out Quarantined rows.
6. Prepare a two-minute explanation of the largest source, review risks and your recommended next action.

## Method references

These references inform the conceptual scope definitions. They do not supply the exercise factors.

- [GHG Protocol Corporate Value Chain Standard](https://ghgprotocol.org/sites/default/files/standards/Corporate-Value-Chain-Accounting-Reporing-Standard_041613_2.pdf)
- [GHG Protocol Scope 2 Guidance](https://ghgprotocol.org/scope-2-guidance)
- [GHG Protocol Scope 3 calculation guidance](https://ghgprotocol.org/scope-3-calculation-guidance-2)
- [UNFCCC project activities and verification](https://cdm.unfccc.int/Projects/diagram.html)

Corporate inventory checks can support MRV skills. Carbon-credit projects additionally require applicable methodologies, baselines, monitoring and independent verification under the relevant program.
