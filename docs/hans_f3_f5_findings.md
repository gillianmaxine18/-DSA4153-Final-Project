# F3 & F5 Findings: Price Coverage Gaps & 2019 RTL Structural Comparison

## 1. Non-Reporting Price Locations & Batanes Exclusion (F3)
- Auditing `data/prices_all.csv` across all 16 provinces in Regions I, II, and III confirms that **Batanes** (Region II) has **zero valid farmgate price records** across the 2014–2025 observation window.
- Imputing Batanes prices from Cagayan Valley regional medians would fabricate market series for an isolated island province without commercial palay farmgate reporting. Consequently, Batanes is explicitly flagged in `palay/validation.py` and excluded from price-dependent Q1–Q3 rankings while remaining documented in coverage audits.

## 2. Pre-RTL (2014–2018) vs. Post-RTL (2019–2025) Benchmark (F5)
- `palay/visualization.py` embeds a vertical policy-regime marker at **2019** (enactment of Republic Act No. 11203, the Rice Tariffication Law) across `outputs/price_trends.png`.
- Exact regional and provincial pre/post-2019 medians and shifts are exported in:
  - `outputs/rtl_benchmark_year_medians.csv`
  - `outputs/rtl_before_after_by_region.csv`
  - `outputs/rtl_before_after_by_province.csv`
