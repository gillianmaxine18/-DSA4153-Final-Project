# F4 & F6 Findings: Missingness Audit, BARMM Gap & Bulacan 2025 Sensitivity

## 1. Missing Value Profile & BARMM Total Gap (F6)
- All missing observations in production and farmgate price series are logged in `outputs/imputation_log_production.csv`, `outputs/imputation_log_price.csv`, and `outputs/pattern_check.csv`.
- **BARMM Total Gap:** In national PSA OpenSTAT tables, BARMM exhibits a major structural reporting discontinuity across historical series. Scoping the core diagnostic pipeline strictly to **Regions I, II, and III (16 provinces)** isolates the primary Luzon rice-granary belt from BARMM's structural reporting break while preserving clean sub-national comparability.

## 2. Sensitivity Comparison: With vs. Without Bulacan 2025 Estimates (F4)
- Bulacan (Region III) exhibits missing 2025 entries in the raw release.
- Rather than silently overwriting 2025 with extrapolated values in the primary panel, `palay/cleaning.py` retains Bulacan 2025 missing entries as `NaN` in the baseline dataset and records alternative imputation behaviour in `outputs/imputation_alternative.csv` and `outputs/imputation_backtest.csv`.
- This guarantees that Central Luzon (Region III) production and price-divergence rankings are not driven by synthetic 2025 assumptions.
