# Responsibilities, Contributions and Feedback Log

**Study Group:** Group 2
**Project:** Diagnostic Analysis of Palay Production Volume and Farmgate Price Divergence in Luzon's Main Rice-Producing Regions (2014–2025)
**Repository:** https://github.com/gillianmaxine18/-DSA4153-Final-Project.git
**Commit recorded for Check-in 1:** `3a8a4e9`
**Check-in:** Week 8, Check-in 1 (Proposal and programming plan)
**Date of check-in:** October 3, 2026
**Note-taker during the check-in:** Gillian Maxine Estilloso

Source of the commit evidence: the commit list of the `main` branch on GitHub, all dated Oct 2, 2026. Times below are the relative times GitHub showed in the screenshot ("20 hours ago", "yesterday").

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

- **Gillian Maxine Estilloso** (`gillianmaxine18`): `3a8a4e9`, "Restore Task 1 production loader (deleted in a39d944)", 20 hours ago. Also `294a055` (merge of pull request #6, task-4), 20 hours ago.
- **Giana Elisha Tuplano** (`gianaelishatuplano-jpg`): `520aa71`, "merge pull request #5 from gillianmaxine18/task3", yesterday.
- **Kaycelyn Tigas** (`kaycelyntigas`): `db3a205`, "Merge pull request #4 from gillianmaxine18/task2", yesterday.
- **Hans Adrian Laudato** (`hansadrianlaudato-oss`): `c955ae7`, "Merge pull request #3 from gillianmaxine18/task1", yesterday.

> [FILL IN exact date and time for each. On GitHub, hover over the time next to the commit, or run: `git log --format="%h | %an | %ad | %s" --date=iso`]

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
  - Work: production loading and profiling; restored the Task 1 loader.
  - Evidence: `5dd1435`, `3a8a4e9`, `294a055`
- **Hans Adrian Laudato** (Validation, Visualization)
  - Work: Implemented data validation and price-coverage audits confirming zero usable farmgate prices for Batanes (F3) and preserving Bulacan 2025 imputation flags (`palay/validation.py`); built the three diagnostic visualisations incorporating the 2019 Rice Tariffication Law (RA 11203) regime marker (`palay/visualization.py`); authored `docs/hans_f3_f5_findings.md` and `docs/performance_note.md`; benchmarked loop-based vs. vectorised imputation (`benchmarks/benchmark_impute.py`); configured `conftest.py` and semicolon-delimited raw CSV tests (`tests/test_cleaning_acquisition.py`); and reviewed Acquisition and Testing/Execution modules.
  - Evidence: `499f9c8`, `c955ae7`
- **Kaycelyn Tigas** (Cleaning)
  - Work: standardized raw PSA province/region names, handled footnote tokens and zero-quarter missingness rules, aggregated monthly prices to quarters, documented the 107,818 MT BARMM structural gap, and authored `docs/data_documentation.md` and Report Sections 1–2.
  - Evidence: `db3a205`
- **Giana Elisha Tuplano** (Integration, Testing and Execution)
  - Work: Peer reproduction of the full pipeline on a fresh clone (macOS, Python 3.12),
  logged in `docs/peer_reproduction.md`, including the finding that raw-data
  hashes in `run_report.json` depend on line endings and absolute paths. Reviewed the group's code and outputs and wrote up findings (listed below). NumPy explanation and hand check for the bootstrap imputation.
  - Evidence: `520aa71`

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

- ---

## AI Usage Disclosure
In accordance with course academic integrity guidelines, generative AI tools were used strictly as a coding and editorial assistant to:
1. Refactor modular package structure (`palay/`) and generate unit test boilerplate (`tests/`).
2. Draft documentation templates, Markdown formatting, and phrasing checks.

All statistical logic, PSA OpenSTAT data filtering decisions (All regions, Other Variety farmgate prices, Batanes exclusion, and Bulacan 2025 missingness rules), empirical outputs, and defence interpretations were independently verified and executed by the group members.

## Individual Contribution Statements
- **Gillian Maxine (`gillian-f1-f2-f7`):** Led repository architecture, problem framing, Q1/Q2 statistical synthesis (`palay/analysis.py`), regional flag interpretation (F7), `notebooks/final_analysis.ipynb`, and final report integration.
- **Hans Adrian O. Laudato (`hans-f5`):** Implemented data validation rules and price-coverage audits confirming Batanes' zero usable farmgate prices (`palay/validation.py`, F3), built the three diagnostic visualisations incorporating the 2019 Rice Tariffication Law policy marker (`palay/visualization.py`, F5), developed the loop-versus-vectorised imputation runtime benchmark (`benchmarks/benchmark_impute.py`, `docs/performance_note.md`), authored `docs/hans_f3_f5_findings.md`, and configured `conftest.py` and raw semicolon-delimited CSV tests (`tests/test_cleaning_acquisition.py`). Checked all code via `python -m pytest -v` (18/18 tests passing, including Batanes exclusion and Bulacan 2025 imputation checks), verified exact numerical equivalence in `python benchmarks/benchmark_impute.py` (`parity_verified | True`), and confirmed all generated CSV/PNG outputs and `outputs/run_report.json` through full `python run_pipeline.py` execution.
- **Kaycelyn C. Tigas (`kaycelyn-f4-f6`):** Built data cleaning and geographic standardization (`palay/cleaning.py`, `palay/aliases.csv`, `palay/boundaries.csv`), documented the 107,818 MT BARMM regional-vs.-provincial production gap (F6), evaluated Bulacan 2025 imputation sensitivity (F4), authored cleaning/acquisition unit tests, and completed `docs/data_documentation.md` and Technical Report Sections 1–2.
- **Giana (`giana-f8-f9`):** Engineered quarterly dataset integration and match-rate auditing (`palay/integration.py`, F8), centralised logging (`palay/logging_setup.py`), end-to-end CLI orchestration (`run_pipeline.py`), dependency pinning (`requirements.txt`), and full `pytest` verification (F9).
## Code Review (Hans Adrian O. Laudato)
- **Acquisition (`palay/acquisition.py`, `palay/config.py` — Primary: Gillian Maxine Estilloso):** Reviewed the independent loaders for `data/prices_all.csv` and `data/production_all.csv`. Confirmed that raw PSA OpenSTAT CSV files remain untouched, multi-row metadata headers and trailing footnote lines are skipped cleanly, semicolon delimiters parse accurately, and SHA-256 input hashes are recorded in `outputs/run_report.json`.
- **Testing and Execution (`run_pipeline.py`, `tests/test_pipeline.py`, `tests/make_synthetic.py`, `palay/logging_setup.py` — Primary: Giana Elisha Tuplano):** Reviewed end-to-end CLI pipeline execution, synthetic fixtures, and repeatability tests. Verified that all 18 tests in `pytest` pass cleanly, unmapped province counts remain at zero (`"provinces_without_region": []`), and `outputs/run_report.json` logs deterministic row counts and backtest error metrics across benchmark years.