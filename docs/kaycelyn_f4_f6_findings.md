# F4 & F6 Findings: Missingness Audit, BARMM Gap & Bulacan 2025 Sensitivity

## 1. Missing Value Profile & BARMM Total Gap (F6)
- Every estimated or still-missing value is logged in `outputs/imputation_log_production.csv` and `outputs/imputation_log_price.csv`. In the all-region run, 8 production quarters and 6 price quarters were estimated, and 420 price province-quarters remain missing because there is too little history.
- **BARMM total gap:** all regions are included in the pipeline, including BARMM. In the PSA OpenSTAT tables, BARMM's regional production exceeds the sum of its listed provinces by **107,818 MT**. The gap is unexplained. It is documented in `docs/data_documentation.md` and kept in the data and not forced to balance.

## 2. Sensitivity: With vs. Without Bulacan 2025 Estimates (F4)
- Bulacan's 2025 prices are missing in the raw release.
- The pipeline estimates them from the province's own history (bootstrap) and marks them as estimated (`outputs/imputation_log_price.csv`). The "observed only" results exclude them. The "with imputed" results are shown only as a sensitivity check.
- The two estimation methods disagree. The historical-trend estimate is 19.4-28.2 PHP/kg, and the peer-change estimate is 12.6-20.3 PHP/kg (`outputs/imputation_alternative.csv`). With the historical-trend value, Bulacan 2025 is flagged as an outlier (modified z = 4.72).
- In the backtest, the historical-trend method misses hidden values by a median of 49.07% and the peer method by 4.07% (`outputs/imputation_backtest.csv`).
- **Decision:** the main conclusions use observed prices only, so Central Luzon's rankings are not driven by estimated 2025 values.