# Palay production and farmgate price pipeline (DSA4153, Group 2)

Applies the instructor's suggestions to all regions, 2014-2025.

## How to run
Run these from the project folder (Python 3 required).

```
python -m pip install -r requirements.txt
python -m pytest -q tests
python run_pipeline.py
```

The last command reads `data/production_all.csv` and `data/prices_all.csv` (all regions) and
writes `outputs/`. Both raw files keep every year PSA exported; the code selects 2014-2025.

To download them again, run `python download_psa.py`, or export from PSA OpenSTAT as
semicolon-separated CSV (title line, blank line, then places in rows and periods in columns).
Keep the dots before place names. Do not open and re-save the files in Excel.

**Check `outputs/run_report.json` before reading any result:** warnings, places per level,
unmatched provinces, provinces without a region, unknown symbols, dropped provinces, imputed
counts and the backtest error.

## Flowchart
```mermaid
flowchart TD
    A[Raw PSA CSV files] --> B[Standardize names, symbols, periods]
    B --> C[Remove exact duplicates; stop on conflicts]
    C --> D{Any usable price?}
    D -- no --> E[Drop from price analysis only; log]
    D -- yes --> F{Gap with 5+ past changes and previous year observed?}
    F -- yes --> G[Bootstrap estimate; flag]
    F -- no --> H[Keep as is]
    G --> I[Join by province and quarter]
    H --> I
    I --> J[Flag outliers but keep them]
    J --> K[Q1 price change]
    J --> L[Q2 correlation]
    J --> M[Q3 regional flags]
    J --> N[Pattern vs memorization check]
    K & L & M & N --> O[Tables and charts, with and without imputed values]
```

## Where each suggestion is applied
| Suggestion | Code | Output |
| --- | --- | --- |
| Main problem and sub-problems | In the proposal document | |
| Flowchart / pseudocode | Flowchart above; module docstrings | |
| Standardize by program; special characters | `palay/cleaning.py`, `palay/aliases.csv` | `run_report.json` |
| No duplicated data | `cleaning.drop_duplicates`; no resampled rows are added | `run_report.json` |
| All regions | Regions are read from the file hierarchy; none are hard-coded | |
| Drop only if truly no data (Batanes) | `validation.drop_empty_provinces` | `run_report.json` |
| Historical trend + bootstrap (Bulacan 2025) | `validation.impute` | `imputation_log_*.csv` |
| Check the estimate | `validation.backtest` | `imputation_backtest.csv`, `imputation_alternative.csv` |
| Correlation, not association | `analysis.correlation_table` | `q2_correlation.csv` |
| Compare by region | `analysis.regional_flags` | `q3_*.csv` |
| One series, show 2019 policy | `visualization.price_trends` | `price_trends.png` |
| Keep outliers, study them | `analysis.flag_outliers` | `outliers.csv`, `growth_scatter.png` |
| Learn patterns, not memorize | `analysis.pattern_check` | `pattern_check.csv` |
| Conclude, do not assume | The code writes computed results only | all outputs |

## Notes
- Settings marked PROPOSED in `palay/config.py` need instructor approval.
- The pattern check trains on 2016-2022 (2015 supplies the previous-year change) and tests on
  2023-2025. A model is useful only if its test error beats both baselines.
- Many correlations are computed; do not pick out one small p-value on its own.
- `tests/make_synthetic.py` creates random test data. Never report numbers from it.
- Current results use the all-region files downloaded Nov 30, 2026. The Week 8 files (Regions
  I-III) are kept in Git history, not in this version.

## Loading and data quality profiling (all regions)
```
python profile_all_regions.py
```
Uses the functions in `src/`, updated for all regions. Results are saved in
`outputs_profiling_all/`: `profiling_report.txt`, `quality_by_province.csv` and
`match_rate_by_region.csv`. `python inspection_script.py` runs the same profiling and also
prints the variable-to-question map.

## 2019 Rice Tariffication Law, before and after
Written by `run_pipeline.py` using observed prices only (nominal, benchmark years). 2014 and 2017
are "before"; 2020, 2023 and 2025 are "after". The tables describe changes; they do not show that
the law caused them.
- `outputs/rtl_before_after_by_region.csv`: median price before and after, per region and nationwide
- `outputs/rtl_before_after_by_province.csv`: the same for each province
- `outputs/rtl_benchmark_year_medians.csv`: national median price in each benchmark year

## How the all-region files are handled
| Situation in the PSA files | Rule | Where to check |
| --- | --- | --- |
| Negros Occidental, Negros Oriental, Siquijor and Sulu listed under two regions | Keep the reported values; use the region of the latest value (Negros Island Region for the first three) | `listed_under_two_regions`; `years_flagged_old_regions` in `q3_summary.csv` |
| Maguindanao split into del Norte and del Sur from 2024 | Add the parts' production; use the undivided province's price | `palay/boundaries.csv`, `combined_boundaries` |
| City of Davao, Zamboanga City and Davao Occidental show years of zeros | 8 or more zero quarters in a row are treated as not reported (PROPOSED) | `zero_quarters_treated_as_missing` |
| City of Davao and Zamboanga City 2021 then estimated | Flagged estimates; PSA may have counted this harvest elsewhere, so confirm | `imputation_log_production.csv` |
| Many price gaps in some provinces | Left missing unless the rules allow an estimate; flags rechecked with full years only | `years_flagged_full_year` in `q3_summary.csv` |
| Highly urbanized cities listed like provinces | Treated as province-level places | `annual_panel.csv` |
