# Diagnostic Analysis of Palay Production Volume and Farmgate Price Divergence Across Philippine Regions (2014–2025)

**DSA4153 Final Project, Group 2**
**Members:** Gillian Maxine Estilloso, Hans Adrian Laudato, Kaycelyn Tigas, Giana Elisha Tuplano
**Repository:** https://github.com/gillianmaxine18/-DSA4153-Final-Project
**Final commit:** `<PASTE FINAL COMMIT HASH>` (branch `main`)
**Tested with:** Python 3.12 (Python 3.14 failed to install the pinned dependencies; see `docs/peer_reproduction.md`)

A reproducible Python pipeline that loads two Philippine Statistics Authority (PSA) tables, palay volume of production and palay farmgate prices, cleans and validates them, joins them by province and quarter, and answers three analytical questions for all 17 regions.

## 1. Problem and audience

Rice farmers' income depends on both how much they harvest and the farmgate price they receive. The two do not always move together, and support decisions (buying stations, post-harvest help) are made province by province, while policy discussion often stays at the national level.

**Main problem:** which provinces combine high or growing palay production with weak farmgate prices, and how has farmgate price moved across regions before and after the 2019 Rice Tariffication Law (RA 11203)?

**Audience:** Department of Agriculture regional field offices and provincial agriculture offices.

**Sub-problems:** (1) acquire both tables repeatably, (2) clean and standardize place names and missing values, (3) join the two tables and report the match rate, (4) measure price change by province and region, (5) relate production growth to price growth, (6) compare prices before and after 2019, (7) flag provinces with persistently high production and low price, (8) test and document the workflow.

## 2. Analytical questions

1. **Price change:** how did annualized farmgate price change across provinces and regions over the benchmark years 2014, 2017, 2020, 2023 and 2025?
2. **Correlation:** across provinces, is production growth correlated with price growth? (Spearman rank correlation; correlation is not causation.)
3. **Outliers:** which provinces repeatedly have high production with a price below their regional median, and how stable is that across the benchmark years?

## 3. Main results (observed values only)

- **Coverage:** 86 provinces and cities in 17 regions. 79 have price data; 7 have none (Bacolod City, Batanes, Butuan City, Dinagat Islands, Puerto Princesa City, Sulu, Tawi-tawi) and are left out of price analysis.
- **Q2:** nationwide Spearman correlation between production growth and price growth is 0.086 (p = 0.495, n = 66 provinces), so there is no clear relationship nationwide. Region III is 0.943 (p = 0.005) but with only 6 provinces.
- **Q3:** 13 provinces were flagged in at least 3 of the 5 benchmark years. Eight were flagged in 4 of 5 years: Agusan del Sur, Antique, Apayao, Davao de Oro, Northern Samar, Samar, Surigao del Sur and Zamboanga Sibugay.
- **2019 law (descriptive, nominal prices):** the nationwide median farmgate price was about PHP 18.62/kg before (2014, 2017) and PHP 17.88/kg after (2020, 2023, 2025), a change of -4.76%. 56 of 70 provinces were lower after. This describes what happened and does not show the law caused it.
- Full tables are in `outputs/`.

### 3.1 Last commit by each member

Commit dates are taken from `git log --all --format="%h | %an | %ad | %s" --date=iso`. All times are UTC+08:00.

- **Gillian Maxine Estilloso** (`gillianmaxine18`): `3a8a4e9`, "Restore Task 1 production loader (deleted in a39d944)", 2026-10-02 21:57:14. Also `294a055` (merge of pull request #6, task-4), 2026-10-02 21:47:51.
- **Giana Elisha Tuplano** (`gianaelishatuplano-jpg`): `520aa71`, "merge pull request #5 from gillianmaxine18/task3", 2026-10-02 21:45:22.
- **Kaycelyn Tigas** (`kaycelyntigas`): `db3a205`, "Merge pull request #4 from gillianmaxine18/task2", 2026-10-02 21:41:28.
- **Hans Adrian Laudato** (`hansadrianlaudato-oss`): `c955ae7`, "Merge pull request #3 from gillianmaxine18/task1", 2026-10-02 21:33:05.

## 4. Data and access

| File | Source | Content |
| --- | --- | --- |
| `data/production_all.csv` | PSA OpenSTAT table `2E/CS/0012E4EVCP0.px` | Palay volume of production (metric tons), by region and province, quarterly |
| `data/prices_all.csv` | PSA OpenSTAT table `2M/NFG/0032M4AFN01.px` | Palay farmgate price (PHP/kg), by region and province, monthly |

- The raw files are kept exactly as downloaded and are never changed. `run_pipeline.py` records a SHA-256 hash of each file.
- The data is public PSA statistics and is included in the repository. If it ever has to be downloaded again, use PSA OpenSTAT (https://openstat.psa.gov.ph) or `python download_psa.py`. Full details, the data dictionary and quality checks are in `docs/data_documentation.md`.
- Integration key: standardized province name, year and quarter (prices are averaged from months to quarters).

## 5. How to run

```powershell
git clone https://github.com/gillianmaxine18/-DSA4153-Final-Project.git
cd -DSA4153-Final-Project
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python run_pipeline.py
python profile_all_regions.py
```

- `python -m pytest -q` runs the automated tests.
- `python run_pipeline.py` runs acquisition, cleaning, imputation, integration, analysis and charts, and writes everything to `outputs/`.
- `python profile_all_regions.py` writes the loading and data-quality report to `outputs_profiling_all/`.
- The analysis notebook is `notebooks/final_analysis.ipynb` (HTML export: `notebooks/final_analysis.html`). Open it after running the pipeline.

## 6. Folder structure

| Path | What it holds |
| --- | --- |
| `palay/` | Pipeline modules: `acquisition`, `cleaning`, `validation`, `integration`, `analysis`, `policy`, `visualization`, `config`, `logging_setup`; reference tables `aliases.csv` and `boundaries.csv` |
| `src/` | Week 8 loading and profiling functions (tasks 1 to 3) |
| `run_pipeline.py` | Runs the whole workflow |
| `profile_all_regions.py` | Data-quality profiling for all regions |
| `download_psa.py` | Optional helper to download the PSA tables |
| `data/` | Raw PSA files |
| `outputs/` | Result tables, charts, `run_report.json` |
| `outputs_profiling_all/` | Profiling report and quality tables |
| `tests/` | Automated tests |
| `benchmarks/` | Efficiency measurement |
| `notebooks/` | Analysis notebook and HTML export |
| `docs/` | Data documentation, NumPy explanation, debugging example, performance note, peer reproduction record, member findings |
| `03_Responsibilities_Contributions_Feedback.md` | Responsibility matrix, contribution and review log, individual statements |

## 7. Output locations

- Tables: `outputs/q1_price_change.csv`, `q2_correlation.csv`, `q3_summary.csv`, `q3_yearly_flags.csv`, `rtl_before_after_by_region.csv`, `rtl_before_after_by_province.csv`, `annual_panel.csv`, `clean_quarterly_joined.csv`.
- Figures: `outputs/price_trends.png`, `growth_scatter.png`, `flag_ranking.png`.
- Checks: `outputs/run_report.json`, `imputation_log_price.csv`, `imputation_log_production.csv`, `imputation_backtest.csv`, `match_rate_by_region.csv`.

## 8. Limitations

- Prices are nominal (not adjusted for inflation). The 2019 comparison is descriptive only.
- 7 places have no price data. Price match rate across all regions is about 81%.
- Missing values are estimated by bootstrapping, but the historical-trend method is unreliable in hidden-value tests (median error 49.07%; the neighbor-based method 4.07%). All conclusions use observed values only, and estimated values are shown separately as a sensitivity check.
- BARMM's regional production exceeds the sum of its listed provinces by 107,818 MT. The gap is unexplained and is kept and documented.
- Province boundary changes (Negros Island Region, Maguindanao split) are handled by documented rules; see `docs/data_documentation.md`.
- Benchmark-year comparisons use 5 years, not every year.
- The raw-file hashes in `run_report.json` differ between Windows and other systems because of line endings (see `docs/peer_reproduction.md`).

## 9. Assistance disclosure

The group used Claude (Anthropic) to help improve the Python pipeline (palay/, src/, run_pipeline.py), and on how to do the documentation.

- **Purpose:** debugging and correcting
- **Affected work:** the pipeline code, charts and documentation listed above.
- **Verification:** automated tests (18 passing), a cross-check of the results against the raw PSA files, and a peer reproduction by a second member (`docs/peer_reproduction.md`). Every member reviewed and can explain the code they are responsible for.
- **Other sources:** PSA OpenSTAT data; pandas, NumPy, SciPy and Matplotlib documentation.