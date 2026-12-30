# Corporate Carbon Inventory

## Executive brief

**Reporting period** 2025  
**Boundary** Three fictional manufacturing sites, operational emissions and purchased goods  
**Calculated footprint** 4,035.818 tCO₂e, including 351.807 tCO₂e provisional

### Findings

- Purchased goods account for 2,240.889 tCO₂e, approximately 55.5% of calculated emissions. This is the largest included scope.
- Aster Metals contributes 771.371 tCO₂e, approximately 34.4% of included purchased-goods emissions. Request supplier-specific activity and factor documentation to improve the estimate.
- Of 254 input rows, 222 are accepted under the exercise rules, 19 are provisional and 13 are quarantined. Accepted emissions total 3,684.011 tCO₂e.

### Recommended actions

1. Resolve missing or pending evidence for the 19 provisional rows. Keep their 351.807 tCO₂e visibly separate until reviewed.
2. Investigate the 13 quarantined rows with site owners. Correct duplicate IDs and unit, factor or quantity errors using source records. Recalculate after corrections.
3. Prioritize steel suppliers for data collection because of their contribution to the included Scope 3 estimate. Assess data quality before interpreting differences as supplier performance.

### Interpretation

The figures describe a synthetic, partial inventory. Quarantined rows are excluded and may change the total once corrected. Scope 3 covers purchased goods only. Fixed illustrative factors do not establish actual supplier emissions or verified reductions.

### Technical approach

Python joins activity, factor and evidence registers, validates records and publishes a review queue. SQLite queries reproduce scope and supplier summaries. Excel provides a formula-based review view. The offline dashboard presents scope, trend, supplier and quality results.
