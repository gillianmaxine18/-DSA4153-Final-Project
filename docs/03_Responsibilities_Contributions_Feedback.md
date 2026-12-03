---
## AI Usage Disclosure
In accordance with course academic integrity guidelines, generative AI tools were used strictly as a coding and editorial assistant to:
1. Refactor modular package structure (`palay/`) and generate unit test boilerplate (`tests/`).
2. Draft documentation templates, Markdown formatting, and phrasing checks.

All statistical logic, PSA OpenSTAT data filtering decisions (Regions I–III, Other Variety farmgate prices, Batanes exclusion, and Bulacan 2025 missingness rules), empirical outputs, and defence interpretations were independently verified and executed by the group members.

## Individual Contribution Statements
- **Gillian Maxine (`gillian-f1-f2-f7`):** Led repository architecture, problem framing, Q1/Q2 statistical synthesis (`palay/analysis.py`), regional flag interpretation (F7), `notebooks/final_analysis.ipynb`, and final report integration.
- **Hans Adrian O. Laudato (`hans-f5`):** Implemented validation rules (`palay/validation.py`), diagnostic visualisations with the 2019 RTL policy marker (`palay/visualization.py`), price-coverage auditing including Batanes (F3), and imputation runtime benchmarking (`benchmarks/benchmark_impute.py`).
- **Kaycelyn (`kaycelyn-f4-f6`):** Built data cleaning and geographic standardisation (`palay/cleaning.py`, `palay/aliases.csv`, `palay/boundaries.csv`), documented the BARMM structural total gap (F6), evaluated Bulacan 2025 sensitivity (F4), and authored cleaning/acquisition unit tests.
- **Giana (`giana-f8-f9`):** Engineered quarterly dataset integration and match-rate auditing (`palay/integration.py`, F8), centralised logging (`palay/logging_setup.py`), end-to-end CLI orchestration (`run_pipeline.py`), dependency pinning (`requirements.txt`), and full `pytest` verification (F9).
