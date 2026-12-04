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

### 5.2 Output Files (`outputs/`) - column names taken from the files the pipeline actually writes

| File | Columns | Meaning |
| :--- | :--- | :--- |
| `clean_quarterly_joined.csv` | `key, province, region, year, quarter, production, prod_imputed, price, price_imputed, n_months` | Province-quarter panel. `production` in MT; `price` in PHP/kg (mean of the quarter's monthly prices); `n_months` = months with a price; `*_imputed` = True if estimated |
| `annual_panel.csv` | `key, province, region, year, price, price_quarters, production, prod_quarters, price_imputed, prod_imputed` | Province-year panel. `price` = annual mean PHP/kg; `production` = annual MT; `*_quarters` = quarters available |
| `q1_price_change.csv` | `key, province, region, price_growth, production_growth, interval, rank_national, rank_in_region, run` | Annualized price and production growth per province per benchmark interval, with ranks. `run` = observed only / with imputed |
| `q2_correlation.csv` | `run, interval, group, n, spearman, spearman_p, pearson, pearson_p` | Correlation of production growth and price growth (nationwide and per region); `n` = provinces |
| `q3_yearly_flags.csv` | `key, province, region, year, price, production, price_imputed, prod_imputed, price_gap, flag, run` | Per benchmark year: whether the province has high production and a price below its regional median (`flag`); `price_gap` = difference from the regional median |
| `q3_summary.csv` | `key, province, region, years_compared, years_flagged, persistent, years_flagged_strict, persistent_strict, years_compared_full_year, years_flagged_full_year, persistent_full_year, years_flagged_old_regions, run` | Years flagged per province; `persistent` = flagged in at least 3 years; the other columns are robustness checks |
| `outliers.csv` | `key, province, region, year, price, price_quarters, production, prod_quarters, price_imputed, prod_imputed, price_change, production_change, uses_imputed, modified_z, is_outlier` | Year-on-year changes with modified z-score; outliers are flagged and kept, not removed |
| `rtl_before_after_by_region.csv` | `group, provinces, median_pre_2019_php_kg, median_post_2019_php_kg, median_change_pct, provinces_higher_after, provinces_lower_after, median_change_2017_to_2020_pct` | 2019 Rice Tariffication Law before/after medians (pre = 2014, 2017; post = 2020, 2023, 2025), nominal |
| `rtl_before_after_by_province.csv` | `key, province, region, pre_2019_avg, post_2019_avg, price_2017, price_2020, change_pct, change_2017_to_2020_pct` | Same comparison per province |
| `rtl_benchmark_year_medians.csv` | `year, provinces, median_php_kg` | Nationwide median price in each benchmark year |
| `imputation_log_price.csv`, `imputation_log_production.csv` | `province, year, quarter, history, status` | Audit log of every estimated or still-missing value |
| `imputation_backtest.csv` | `region, province, year, quarter, actual, estimate, abs_pct_error, peer_estimate, peer_abs_pct_error` | Hidden-value test of the two estimation methods |
| `imputation_alternative.csv` | `province, year, quarter, historical_trend, peer_change, peers` | Side-by-side estimates from the two methods |
| `match_rate_by_region.csv` | `region, observed_pct, after_imputation_pct` | Share of province-quarters with both production and price |
| `pattern_check.csv` | `model, train_mae, test_mae, n_train, n_test` | Out-of-sample check against a baseline |
| `run_report.json` | (JSON) | Warnings, place counts, dropped provinces, imputation counts, backtest errors, raw-file hashes |