# Data Documentation & Schema Specification — Palay Production and Farmgate Prices (All Regions, 2014–2025)

## 1. Data Sources, Provenance, and Access Details
- **Source Agency:** Philippine Statistics Authority (PSA) — OpenSTAT PX-Web API (`https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB`)
- **Access Date:** November 30, 2026 (downloaded via `download_psa.py` as semicolon-delimited CSV files)
- **Data Version & Coverage:** All Philippine administrative regions and provinces, covering quarterly observations from **2014 Q1 to 2025 Q4** (raw files preserve all exported PSA periods; the pipeline selects 2014–2025).

| Dataset File | PSA PX-Web Table Code & Endpoint | Granularity & Selection Filter | Format & Units |
| :--- | :--- | :--- | :--- |
| `data/production_all.csv` | `2E/CS/0012E4EVCP0.px` (`.../DB/2E/CS/0012E4EVCP0.px`) | Region / Province × Year (2014–2025) × Quarter (Q1–Q4); `ecosystem/croptype` = `"Palay"`, all geolocations | Semicolon-separated CSV (`;`), wide format (places in rows, `YYYY Quarter Q` in columns); **Metric Tons (MT)** |
| `data/prices_all.csv` | `2M/NFG/0032M4AFN01.px` (`.../DB/2M/NFG/0032M4AFN01.px`) | Region / Province × Year (2014–2025) × Month (aggregated to Q1–Q4); `commodity` containing `"other variety, dry"` or `"fancy, dry"`, all geolocations | Semicolon-separated CSV (`;`), wide format (places in rows, `YYYY Month` in columns); **PHP per kilogram (PHP/kg)** |

- **Raw Data Preservation:** Both files in `data/` are preserved unmodified as downloaded (`download_psa.py` never overwrites existing raw files, and files must not be re-saved in Excel so leading hierarchy dots before place names remain intact).

---

## 2. Usage Conditions and Responsible Use
- **License / Terms:** PSA OpenSTAT statistical tables are public-domain Philippine government data released for open research, policy evaluation, and educational use.
- **Citation & Attribution:** All outputs and reports attribute the Philippine Statistics Authority (PSA) as the primary data source.
- **Analytical Caution:** Farmgate prices are analyzed in nominal PHP/kg without inflation adjustment; pre/post-2019 comparisons describe observed price changes rather than causal attribution to the Rice Tariffication Law (RA 11203). Synthetic test fixtures (`tests/make_synthetic.py`) are strictly isolated to automated tests and never reported.

---

## 3. Geographic Reference Tables, Integration Keys, and Rules (`palay/`)
- **Primary Integration Keys:** Standardized canonical `province` name, `year` (2014–2025), and `quarter` (`Q1`–`Q4`).
- **`palay/aliases.csv`:** Maps raw PSA spelling variants and historical province/region labels to canonical PSGC-aligned names across **all regions** in the Philippines.
- **`palay/boundaries.csv`:** Defines valid province-to-region hierarchy across **all regions**, reconciles provincial boundary splits (e.g., `Maguindanao` splitting into `Maguindanao del Norte` and `Maguindanao del Sur` starting 2024, where production parts are summed while farmgate price uses the undivided province series), and records the 2019 Rice Tariffication Law (RTL, RA 11203) structural break boundary.
- **Multi-Region & HUC Rules:**
  - Provinces listed under two regions across historical PSA tables (`Negros Occidental`, `Negros Oriental`, `Siquijor`, and `Sulu`) retain their reported values and are assigned to the region of their latest observation (logged in `listed_under_two_regions` and `years_flagged_old_regions` in `outputs/q3_summary.csv`).
  - Highly urbanized cities listed at the province tier in PSA tables (`City of Davao`, `Zamboanga City`) are treated as province-level units in `outputs/annual_panel.csv`.

---

## 4. Data Quality Limitations and Discrepancies
1. **Zero-Quarters Reclassified as Missing (`mark_not_reported`):** Runs of 8 or more consecutive zero quarters are treated as unreported (`NaN`) rather than genuine zero harvests—specifically **City of Davao (17 quarters)**, **Davao Occidental (20 quarters)**, and **Zamboanga City (17 quarters)**.
2. **Excluded Provinces & Remaining Price Gaps:** **7 provinces** without usable price records (including **Batanes**, **Sulu**, and **Tawi-Tawi**) are excluded from price analysis (`validation.drop_empty_provinces`), leaving **420 province-quarter price cells** missing in observed-only runs and **8 production quarters** imputed (`outputs/imputation_log_production.csv`).
3. **Unexplained BARMM Regional Production Discrepancy:** Comparing BARMM's published regional production total against the sum of its constituent provincial rows reveals that **BARMM regional production exceeds the sum of its listed provinces by 107,818 MT**. This discrepancy remains unexplained in the published PSA breakdown and is preserved transparently rather than artificially forced to balance.
4. **Imputation Backtest Uncertainty (Bulacan 2025 Sensitivity):** Historical-trend bootstrap estimates (`validation.impute`) miss observed prices by a **median of 49.07%** in backtests (`outputs/imputation_backtest.csv`) and produce an artificial outlier flag for **Bulacan in 2025** (modified $z = 4.72$; estimated range `19.4–28.2 PHP/kg` vs. `12.6–20.3 PHP/kg` under the peer method). Primary conclusions rely strictly on **observed prices only**, with imputed comparisons reported solely as a sensitivity check.

---

## 5. Data Dictionary

### 5.1 Raw Input Files (`data/`)
| File | Column | Type | Description |
| :--- | :--- | :--- | :--- |
| `data/production_all.csv` | `Ecosystem/Croptype` | string | Crop category filter (`Palay`) |
| `data/production_all.csv` | `Geolocation` | string | Region or province name (with leading dots indicating hierarchy level) |
| `data/production_all.csv` | `2014 Quarter 1` … `2025 Quarter 4` | string / float | Quarterly palay production volume in Metric Tons (`..` denotes missing/not reported) |
| `data/prices_all.csv` | `Geolocation` | string | Region or province name (with leading dots indicating hierarchy level) |
| `data/prices_all.csv` | `Commodity` | string | Palay grade (`Other Variety, dry` / `Fancy, dry`) |
| `data/prices_all.csv` | `2014 January` … `2025 December` | string / float | Monthly farmgate price in PHP/kg (`..` denotes missing/not reported) |

### 5.2 Core Analytical & Diagnostic Outputs (`outputs/`)
| File | Key Columns | Type | Description |
| :--- | :--- | :--- | :--- |
| `clean_quarterly_joined.csv` | `region`, `province`, `year`, `quarter`, `production_mt`, `price_php_kg` | string, int, float | Harmonized province-year-quarter panel joining cleaned production volume (MT) and quarterly averaged farmgate price (PHP/kg) |
| `annual_panel.csv` | `region`, `province`, `year`, `annual_production_mt`, `mean_price_php_kg` | string, int, float | Province-year aggregated panel used for annual growth rates and pre/post-2019 RTL comparisons |
| `q1_price_change.csv` | `province`, `region`, `year`, `pct_change`, `series_type` | string, int, float | Diagnostic output answering Q1 (annualized price trajectories; `observed_only` vs. `with_imputed`) |
| `q2_correlation.csv` | `province`, `region`, `r`, `p_value`, `n_years`, `series_type` | string, int, float | Diagnostic output answering Q2 (Spearman rank correlation between production and price growth) |
| `q3_yearly_flags.csv` & `q3_summary.csv` | `province`, `region`, `year`, `modified_z`, `years_flagged`, `years_flagged_full_year`, `years_flagged_old_regions` | string, int, float | Diagnostic outputs answering Q3 (high-production / low-price divergence screening and multi-year persistence) |
| `outliers.csv` | `province`, `year`, `metric`, `value`, `modified_z`, `series_type` | string, int, float | Individual province-year outliers retained for diagnostic review |
| `rtl_before_after_by_region.csv` & `_by_province.csv` | `region`/`province`, `before_median`, `after_median`, `pct_change`, `n_provinces` | string, float, int | Observed nominal median farmgate prices pre-2019 (2014, 2017) vs. post-2019 (2020, 2023, 2025) |
| `rtl_benchmark_year_medians.csv` | `year`, `median_price_php_kg` | int, float | Nationwide observed median farmgate price per benchmark year (2014, 2017, 2020, 2023, 2025) |
| `imputation_log_price.csv` & `imputation_log_production.csv` | `province`, `year`, `quarter`, `estimated_value`, `rule` | string, int, float | Audit log of every imputed cell and the estimation rule applied |
| `imputation_backtest.csv` & `imputation_alternative.csv` | `province`, `year`, `observed`, `predicted`, `abs_pct_error` | string, int, float | Backtest accuracy check comparing bootstrap trend estimates against observed values and peer-method bounds |
| `match_rate_by_region.csv` | `region`, `total_rows`, `matched_rows`, `match_rate` | string, int, float | Integration match-rate verification across all regions |
| `pattern_check.csv` | `model`, `train_error`, `test_error`, `beats_baselines` | string, float, bool | Out-of-sample generalization check (trained 2016–2022, tested 2023–2025) |
| `run_report.json` | `warnings`, `places_per_level`, `dropped_provinces`, `imputed_counts`, `backtest_error` | JSON object | Machine-readable quality and validation audit summary for the pipeline run |