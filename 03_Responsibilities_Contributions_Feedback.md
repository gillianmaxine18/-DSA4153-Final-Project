# Responsibilities, Contributions and Feedback Log

**Study Group:** Group 2
**Project:** Diagnostic Analysis of Palay Production Volume and Farmgate Price Divergence Across Philippine Regions (2014–2025)
**Repository:** https://github.com/gillianmaxine18/-DSA4153-Final-Project.git
**Commit recorded for Check-in 1:** `3a8a4e9`
**Check-in:** Week 8, Check-in 1 (Proposal and programming plan)
**Date of check-in:** October 3, 2026
**Note-taker during the check-in:** Gillian Maxine Estilloso

Source of the commit evidence: `git log` of the repository (exact timestamps in section 3.1). The Week 8 commits are dated 2 October 2026.
Sections 1 to 6 are the Week 8 check-in record. The final-submission records are in the sections that follow section 6.

---

## 1. Members and GitHub accounts

- Gillian Maxine Estilloso: `gillianmaxine18`
- Hans Adrian Laudato: `hansadrianlaudato-oss`
- Kaycelyn Tigas: `kaycelyntigas`
- Giana Elisha Tuplano: `gianaelishatuplano-jpg`

---

## 2. Responsibilities

### 2.1 Project components (from the proposal)

Each item lists the primary programmer and the reviewer.

- **Acquisition:** load the two CSV files with independent loaders; raw files stay untouched.
  - Primary: Gillian Maxine Estilloso | Reviewer: Hans Adrian Laudato
- **Validation:** drop Batanes; treat Bulacan 2025 as missing, not zero.
  - Primary: Hans Adrian Laudato | Reviewer: Kaycelyn Tigas
- **Cleaning:** standardize province names; exclude the Fancy variety; aggregate monthly prices to quarters.
  - Primary: Kaycelyn Tigas | Reviewer: Giana Elisha Tuplano
- **Integration:** join quarterly prices to quarterly production; report the match rate.
  - Primary: Giana Elisha Tuplano | Reviewer: Gillian Maxine Estilloso
- **Analysis:** annualized price changes; rank correlation; yearly high-production / low-price flags.
  - Primary: Gillian Maxine Estilloso | Reviewer: Kaycelyn Tigas
- **Visualization:** charts and a province ranking of persistent outliers and price shifts.
  - Primary: Hans Adrian Laudato | Reviewer: Giana Elisha Tuplano
- **Testing and Execution:** reproducible pipeline across the benchmark years.
  - Primary: Giana Elisha Tuplano | Reviewer: Hans Adrian Laudato

### 2.2 Week 8 code tasks

- **Task 1, Production Volume Loading and Profiling:** Gillian Maxine Estilloso. File: `src/task1_production_loader.py`
- **Task 2, Farmgate Price Loading and Profiling:** Hans Adrian Laudato. File: `src/task2_price_loader.py`
- **Task 3, Data Quality and Anomaly Profiling:** Kaycelyn Tigas. File: `src/task3_quality_profiling.py`
- **Task 4, Code Integration, Variable Mapping and ZIP Packaging:** Giana Elisha Tuplano. File: `inspection_script.py`
- **Shared helpers:** `src/common.py` (paths, constants, CSV reader), used by all four tasks.

### 2.3 Workload per member (primary / reviewer)

- Estilloso: primary on 2 (Acquisition, Analysis); reviewer on 1 (Integration)
- Laudato: primary on 2 (Validation, Visualization); reviewer on 2 (Acquisition, Testing and Execution)
- Tigas: primary on 1 (Cleaning); reviewer on 2 (Validation, Analysis)
- Tuplano: primary on 2 (Integration, Testing and Execution); reviewer on 2 (Cleaning, Visualization)


---

## 3. Contributions

### 3.1 Last commit by each member

Commit dates are taken from `git log --all --format="%h | %an | %ad | %s" --date=iso`. All times are UTC+08:00.

- **Gillian Maxine Estilloso** (`gillianmaxine18`): `3a8a4e9`, "Restore Task 1 production loader (deleted in a39d944)", 2026-10-02 21:57:14. Also `294a055` (merge of pull request #6, task-4), 2026-10-02 21:47:51.
- **Giana Elisha Tuplano** (`gianaelishatuplano-jpg`): `520aa71`, "merge pull request #5 from gillianmaxine18/task3", 2026-10-02 21:45:22.
- **Kaycelyn Tigas** (`kaycelyntigas`): `db3a205`, "Merge pull request #4 from gillianmaxine18/task2", 2026-10-02 21:41:28.
- **Hans Adrian Laudato** (`hansadrianlaudato-oss`): `c955ae7`, "Merge pull request #3 from gillianmaxine18/task1", 2026-10-02 21:33:05.


### 3.2 Observations

- Every member appears in the history.
- Pull requests seen on `main`: #1 and #3 (Laudato), #4 (Tigas), #5 (Tuplano), #6 (Estilloso). Pull request #2 was not visible in the commit list.
- The author of a merge commit is the person who merged the pull request. It does not show who wrote the code inside it. The list of files each member wrote is in 3.3.
- Task owner and the person who merged each task branch:
  - branch `task1`: task owner Estilloso, merged by Laudato
  - branch `task2`: task owner Laudato, merged by Tigas
  - branch `task3`: task owner Tigas, merged by Tuplano
  - branch `task-4`: task owner Tuplano, merged by Estilloso
- `src/task1_production_loader.py` was deleted twice (`a39d944`, `385462b`) and restored in `3a8a4e9`. It was deleted because of errors in the file.

### 3.3 Contribution summary by member

- **Gillian Maxine Estilloso** (Acquisition, Analysis)
  - Work: production loading and profiling; restored the Task 1 loader; final merge of the all-region data, `src/`, `README`, notebook, and final submission.
  - Evidence: `5dd1435`, `3a8a4e9`, `294a055`, `661505f`, `6986469`, `a3e14f8`
- **Hans Adrian Laudato** (Validation, Visualization)
  - Work: Implemented data validation and price-coverage audits confirming zero usable farmgate prices for Batanes (F3) and preserving Bulacan 2025 imputation flags (`palay/validation.py`); built the three diagnostic visualisations incorporating the 2019 Rice Tariffication Law (RA 11203) regime marker (`palay/visualization.py`); authored `docs/hans_f3_f5_findings.md` and `docs/performance_note.md`; benchmarked loop-based vs. vectorised imputation (`benchmarks/benchmark_impute.py`); configured `conftest.py` and semicolon-delimited raw CSV tests (`tests/test_cleaning_acquisition.py`); and reviewed Acquisition and Testing/Execution modules.
  - Evidence: `499f9c8`, `c955ae7`, `5ad9fde`, `0cded30`
- **Kaycelyn Tigas** (Cleaning)
  - Work: Wrote the Week 8 Task 3 quality profiling script, `docs/data_documentation.md`, `docs/kaycelyn_f4_f6_findings.md` (including the 107,818 MT BARMM structural gap) and Report Sections 1–2. Reviewed and tested the AI-assisted cleaning rules (`palay/cleaning.py`): standardized PSA names, footnote handling, zero-quarter rule and monthly-to-quarterly averaging.
  - Evidence: `db3a205`, `13f7408`
- **Giana Elisha Tuplano** (Integration, Testing and Execution)
  - Work: Peer reproduction of the full pipeline on a fresh clone (macOS, Python 3.12), logged in `docs/peer_reproduction.md`, including the finding that raw-data hashes in `run_report.json` depend on line endings and absolute paths. Reviewed the group's code and outputs. NumPy explanation and hand check for the bootstrap imputation.
  - Evidence: `520aa71`, `0baac8b`, `6ad6bd2`, `0b6b156` (eli is Giana's Git author name)
---

## 4. Check-in record

### 4.1 Outcome (the instructor records one)

- [ ] Approved
- [x] Approved with revisions
- [ ] Revise and resubmit

### 4.2 Questions we asked and the answers

**Q1. Monthly farmgate prices to quarterly averages: is a simple pandas `.mean()` acceptable at this stage, or do you expect a weighted average based on harvest volume?**
- Instructor answer: [Not answered]

**Q2. Inflation risk: should we integrate the CPI dataset now, or keep it as a planned extension for Week 14?**
- Instructor answer: [Not answered]

**Q3. Batanes has 0 usable price values out of 60 months, although production data exists. Should we drop it from the price-joined dataset, or is an imputation method expected?**
- Instructor answer: Drop it if there is truly no price data.

**Q4. Bulacan 2025 has full production but all 12 monthly prices missing. Option A: exclude it from the join and analysis. Option B: impute the missing 2025 prices from historical trends.**
- Instructor answer: Option B (impute).

**Q5. The Rice Tariffication Law (2019) changed the national importation system. Should we segment pre-RTL (2014, 2017) and post-RTL (2020, 2023, 2025), or treat 2014–2025 as one continuous series?**
- Instructor answer: Same treatment (one series), but the difference must be shown.

**Q6. If we include all regions and find missing values, should we drop them or use bootstrapping?**
- Instructor answer: Do not drop as much as possible.

**Q7. To define "weak price growth" for a high-producing province, should we benchmark against the regional average of the same year (geographic disparity) or against its own historical moving average (localized shocks)?**
- Instructor answer: Benchmark by region. The problem statement will shift slightly because we will include all regions.

**Q8. Should 2025 stay as a benchmark year, given the two-year gap from 2023?**
- Instructor answer: [Not answered]

### 4.3 Other instructor remarks

- Try to include all regions.
- Use "correlation", not "association".
- Conclude from the data; do not assume.

---

## 5. Feedback log

Owners follow the component each member is primary on: Estilloso (Acquisition, Analysis), Laudato (Validation, Visualization), Tigas (Cleaning), Tuplano (Integration, Testing and Execution).

**F1**
- Required action: expand the scope to all regions. Re-download both tables for all regions, then update the title, problem statement and audience.
- Owner: Estilloso (Acquisition)

**F2**
- Required action: reword Q2 to use "correlation" instead of "association".
- Owner: Estilloso (Analysis)

**F3**
- Required action: drop Batanes only if it truly has no price data. Keep the validation check that confirms zero usable prices.
- Owner: Laudato (Validation)

**F4**
- Required action: impute the missing Bulacan 2025 prices (Option B), add a flag column that marks imputed values, and show results with and without them.
- Owner: Tigas (Cleaning)

**F5**
- Required action: show the pre-RTL (2014, 2017) and post-RTL (2020, 2023, 2025) difference in the analysis and charts.
- Owner: Laudato (Visualization)

**F6**
- Required action: avoid dropping missing values. Use imputation or bootstrapping where possible and document each case.
- Owner: Tigas (Cleaning)

**F7**
- Required action: benchmark "weak price" against the regional average of the same year, and revise the problem statement toward geographic disparity.
- Owner: Estilloso (Analysis)

**F8**
- Required action: re-run the production-price join for all regions and report the new match rate.
- Owner: Tuplano (Integration)

**F9**
- Required action: back every conclusion in the results with a number from the pipeline, and make sure the pipeline reruns for all regions.
- Owner: Tuplano (Testing and Execution)

---

## 6. Before the check-in

- **A1.** Confirm the instructor can open the repository. Evidence: the link opens in a private window. Owner: Estilloso
- **A2.** Confirm the uploaded ZIP matches commit `3a8a4e9`. Evidence: the same commit is shown in the repository and the proposal. Owner: Tuplano
- **A3.** Fix the slide deck: Group 2, remove unrelated slides, and add the problem and audience, datasets, primary and reviewer list, work plan and instructor questions slides. Evidence: updated deck. Owner: Tigas
- **A4.** Remove the duplicate "Initial Python Inspection" section from the proposal. Evidence: updated PDF. Owner: Laudato
- **A5.** Rehearse the 5-minute presentation, with local files available if the connection fails. Evidence: rehearsal done. Owner: everyone

---

## AI Usage Disclosure
The group used Claude (Anthropic) to help revise the Python pipeline (palay/, src/, run_pipeline.py), and on how to do the documentation.
Purpose: debugging and correcting errors. 
Verification: automated tests (18 passing), a cross-check of the results against the raw PSA files, and a peer reproduction by a second member (docs/peer_reproduction.md). Every member reviewed and can explain the code they are responsible for. 
Other sources: PSA OpenSTAT data; pandas, NumPy, SciPy and Matplotlib documentation.

## Individual Contribution Statements

Each entry covers what each member wrote directly, what AI-drafted code they ran or reviewed (see the AI Usage Disclosure), and how they verified it.

- **Gillian Maxine Estilloso (`gillianmaxine18`):** Built the Week 8 Task 1 production loader (`src/task1_production_loader.py`) and restored it after it was deleted. For the final submission, ran the AI-assisted pipeline (`run_pipeline.py`, `palay/analysis.py`) on the full all-region PSA datasets, merged the team's changes into `main`, adjusted chart colors (`palay/visualization.py`), rewrote the README, executed and exported `notebooks/final_analysis.ipynb` (`notebooks/final_analysis.html`), updated this log, and assembled the technical report PDF, slides PDF, and final ZIP archive. Verified outputs with `python -m pytest -q`, compared the annual price figures and Q2 correlation against a raw PSA cross-check done with Claude's help, and reviewed Giana's integration work (4,128 joined rows, 0 duplicate keys, 7 unmatched provinces). Able to walk through Q1–Q3 logic and the joined table.

- **Hans Adrian O. Laudato (`hansadrianlaudato-oss`):** Built the Week 8 Task 2 price loader (`src/task2_price_loader.py`), the loop-vs.-vectorised imputation benchmark (`benchmarks/benchmark_impute.py`, documented in `docs/performance_note.md`), `docs/hans_f3_f5_findings.md`, `conftest.py`, and raw CSV tests in `tests/test_cleaning_acquisition.py`. Reviewed validation, visualization, and acquisition modules (`palay/validation.py`, `palay/visualization.py`, `palay/acquisition.py`) along with testing and execution code. Verified with `python -m pytest -v`, `python benchmarks/benchmark_impute.py` (confirming identical outputs across both methods), and full `python run_pipeline.py` runs inspecting `outputs/run_report.json` and generated charts. Able to explain the Batanes exclusion, pre/post-2019 comparison, and benchmark results.

- **Kaycelyn C. Tigas (`kaycelyntigas`):** Built the Week 8 Task 3 quality profiling script (`src/task3_quality_profiling.py`), `docs/data_documentation.md`, `docs/kaycelyn_f4_f6_findings.md` (covering the 107,818 MT BARMM gap), and Sections 1–2 of the technical report. Reviewed the cleaning rules (`palay/cleaning.py`, `palay/aliases.csv`, `palay/boundaries.csv`) and validation logic (`palay/validation.py`). Verified by running `python run_pipeline.py` and checking `outputs/run_report.json` (7 locations dropped due to missing price data; 6 price quarters and 8 production quarters imputed) along with `outputs/imputation_backtest.csv`. Able to explain the cleaning rules, Batanes drop rationale, and Bulacan 2025 sensitivity checks.

- **Giana Elisha Tuplano (`gianaelishatuplano-jpg`, author name `eli`):** Built the Week 8 Task 4 integration script (`inspection_script.py`), the fresh-clone peer reproduction log (`docs/peer_reproduction.md` on macOS, Python 3.12), and the NumPy explanation with a manual check (`docs/numpy_explanation.md`). Reviewed integration, testing, and logging modules (`palay/integration.py`, `tests/test_pipeline.py`, `palay/logging_setup.py`). Verified via a clean repository clone, dependency setup, test and pipeline runs, file-by-file comparison against committed outputs, and line-ending hash checks on raw inputs. Able to explain the join, match rate, test suite, and bootstrap logic in the NumPy note.

- --

## Code Review (Hans Adrian O. Laudato)
- **Acquisition (`palay/acquisition.py`, `palay/config.py` — Primary: Gillian Maxine Estilloso):** Reviewed the independent loaders for `data/prices_all.csv` and `data/production_all.csv`. Confirmed that raw PSA OpenSTAT CSV files remain untouched, multi-row metadata headers and trailing footnote lines are skipped cleanly, semicolon delimiters parse accurately, and SHA-256 input hashes are recorded in `outputs/run_report.json`.
- **Testing and Execution (`run_pipeline.py`, `tests/test_pipeline.py`, `tests/make_synthetic.py`, `palay/logging_setup.py` — Primary: Giana Elisha Tuplano):** Reviewed end-to-end CLI pipeline execution, synthetic fixtures, and repeatability tests. Verified that all 18 tests in `pytest` pass cleanly, unmapped province counts remain at zero (`"provinces_without_region": []`), and `outputs/run_report.json` logs deterministic row counts and backtest error metrics across benchmark years.

---

## Code Review (Kaycelyn Tigas)
- **Validation (`palay/validation.py` — Primary: Hans Adrian Laudato):** Ran `python -c "import json; r=json.load(open('outputs/run_report.json')); print(r['provinces_dropped_no_price']); print(r['price_quarters_imputed'], r['production_quarters_imputed'])"`. It printed `['Bacolod City', 'Batanes', 'Butuan City', 'Dinagat Islands', 'Puerto Princesa City', 'Sulu', 'Tawi-tawi']` followed by `6 8`. This confirms that Batanes and the six other locations with zero reported farmgate prices are excluded from price-dependent rankings instead of fabricated, while only 6 price quarters and 8 production quarters are estimated across the remaining panel.
- **Analysis (`palay/analysis.py` — Primary: Gillian Maxine Estilloso):** Ran `python -c "import pandas as pd; q=pd.read_csv('outputs/q2_correlation.csv'); print(q[(q.run=='observed only')&(q.interval=='2014-2025')&(q.group=='ALL')].round(3).to_string())"`. It printed n = 66, Spearman = 0.086 and p = 0.495, which matches the figures reported in the README, so the correlation results in the report trace back to the pipeline output.

---

## Code Review (Giana Elisha Tuplano)
- **Cleaning (`palay/cleaning.py` — Primary: Kaycelyn Tigas):** Ran `python -c "import json; r=json.load(open('outputs/run_report.json')); print(r['production']['zero_quarters_treated_as_missing']); print(r['production']['listed_under_two_regions'].keys()); print(r['production']['combined_boundaries'])"`. It printed `{'City of Davao': 17, 'Davao Occidental': 20, 'Zamboanga City': 17}`, `dict_keys(['Negros Occidental', 'Negros Oriental', 'Siquijor', 'Sulu'])`, and `{'Maguindanao': ['Maguindanao del Norte', 'Maguindanao del Sur']}`, confirming that structural zeros, dual-region listings, and split Maguindanao records are standardized before joining.
- **Visualization (`palay/visualization.py` — Primary: Hans Adrian Laudato):** Inspected `outputs/price_trends.png`, `outputs/growth_scatter.png`, and `outputs/flag_ranking.png`. Verified that all axes include clear units (`PHP per kg` and `%`), titles are readable, the dashed 5 March 2019 RTL vertical marker appears on the regional price trajectory panels, and estimated/imputed points are distinguished in the legend.

---

## Code Review (Gillian Maxine Estilloso)
- **Integration (`palay/integration.py` — Primary: Giana Elisha Tuplano):** Reviewed the join of quarterly production and quarterly farmgate price by `(province, year, quarter)`. Checked `outputs/clean_quarterly_joined.csv`: 4,128 rows (86 provinces × 12 years × 4 quarters) with 0 duplicate keys. Checked `outputs/run_report.json`: the 7 provinces with no price data are listed under `production_only` and `price_only` is empty, so unmatched records are reported and not silently dropped. Confirmed that `outputs/match_rate_by_region.csv` lists all 17 regions.