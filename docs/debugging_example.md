# Pipeline Debugging Log: Geographic Alias Mismatches & Structural Missingness

## 1. Symptom Observed
During initial cross-dataset joins between `data/production_all.csv` and `data/prices_all.csv`, valid province-quarter records failed to merge cleanly, producing artificial unmatched rows and distorting regional match rates.

## 2. Root Cause Analysis
1. **Inconsistent PSA Labels:** Raw PSA OpenSTAT exports mixed parenthetical footnotes, trailing whitespace, and regional prefix conventions across production and farmgate price tables.
2. **Structural vs. Reporting Gaps:** Batanes lacked farmgate price records entirely, while Bulacan contained missing entries in 2025. Treating structural gaps identically to single-quarter reporting gaps risked fabricating prices for non-reporting series.

## 3. Resolution & Verification
- Centralised string normalisation and alias lookup in `palay/aliases.csv` and `palay/cleaning.py` before executing the composite `(province, year, quarter)` join.
- Separated structural missingness (Batanes excluded; Bulacan 2025 preserved as `NaN` with sensitivity logging in `outputs/imputation_alternative.csv`) from bounded within-series interpolation.
- Added automated regression checks in `tests/test_cleaning_acquisition.py` and verified regional match rates in `outputs/match_rate_by_region.csv`.
