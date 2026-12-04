# Peer Reproduction Verification Log

## 1. Environment & Clone Details
- **Repository:** `https://github.com/gillianmaxine18/-DSA4153-Final-Project`
- **Branch Verified:** `main`
- **Commit Hash Tested:** `661505f3a20a70842c80714d4094a2b70f540bb4`
- **Final submission commit:** `<final hash>`
- **Difference between the two:** Commits after `661505f` changed only [list from the diff, e.g. documentation, the notebook title, the benchmark script, the README]. No changes were made to `palay/`, `run_pipeline.py`, `tests/`, `data/` or `requirements.txt`, so the reproduction results apply to the final commit.
- **Tester:** Giana Elisha Tuplano (fresh directory clone, macOS)
- **Python Version:** `Python 3.12.13` (3.12, conda environment `dsa4153`)

## 2. Reproduction Commands Executed
```bash
git clone https://github.com/gillianmaxine18/-DSA4153-Final-Project.git repro-test
cd repro-test
conda create -n dsa4153 python=3.12 -y
conda activate dsa4153
pip install -r requirements.txt
pytest -v
python run_pipeline.py
```

## 3. Verification Checklist
- [x] Fresh environment installed all pinned dependencies with zero conflicts. *(Yes on Python 3.12. On the default Python 3.14 the install failed; see Section 4.)*
- [x] `pytest -v` passed all automated tests with 0 failures. *(18 passed, 14 warnings, all third-party deprecation warnings; see Section 4.)*
- [x] `python run_pipeline.py` regenerated all artifacts in `outputs/` cleanly.
- [x] `outputs/run_report.json`, `outputs/q3_summary.csv`, and `outputs/match_rate_by_region.csv` matched expected baseline metrics. *(`q3_summary.csv` and `match_rate_by_region.csv` are byte-identical to the committed versions. `run_report.json` matches except for the raw-data hashes. See Section 4.)*

## 4. Results, Deviations and Findings

**Output comparison.** I compared each regenerated file with the committed
version using `git diff` and `git show HEAD:<file>`. Four files changed
at all: `pattern_check.csv`, `q1_price_change.csv`, `q2_correlation.csv` and
`run_report.json`. All other files in `outputs/`, including `q3_summary.csv`,
were byte-identical to the committed versions.

| File | Shape | Largest numeric difference |
|---|---|---|
| `q2_correlation.csv` | 540 x 8, same | 1.7e-15 (Pearson); `n` and Spearman identical; text columns identical |
| `q1_price_change.csv` | same | about 1e-16 (one Tarlac cell); all other cells identical |
| `pattern_check.csv` | same | about 3e-17 (one cell, ridge test MAE); all other cells identical |
| `run_report.json` | same | all fields identical (backtest errors, imputation counts) except `raw_sha256` |

The differences are floating-point noise, probably from different library
builds or operation order across platforms. None would change a conclusion.

**Raw-data hashes.** The `raw_sha256` values in `run_report.json` differ from my
run. The data files in my clone are byte-identical to the committed Git blobs
(LF line endings). Hashing the committed files with CRLF line endings gives exactly
the values recorded in the committed report, so those hashes were computed on a
Windows checkout with CRLF. The data content is the same, but the hash is not
portable across operating systems.

**Deviations from the instructions.**
- The default Python on my machine (3.14) could not install the pinned
  SciPy 1.13.1. It had to build from source and needs a Fortran compiler. I used
  a Python 3.12 conda environment instead of `python -m venv`.
- My first baseline snapshot of `outputs/` was taken after a run, so I used Git
  as the baseline instead.
- I restored the regenerated outputs (`git restore outputs outputs_profiling_all`)
  and did not commit them.
- I did not run `profile_all_regions.py`, so the files in `outputs_profiling_all/` were not re-verified.

**Test warnings.** 
- `pytest` reported 14 warnings, all `PyparsingDeprecationWarning`
(`oneOf`, `parseString`, `resetCache` and `enablePackrat` are deprecated in favor of
their snake_case names). All were raised inside matplotlib's own files
(`_fontconfig_pattern.py`, `_mathtext.py`), not in project code. They come from
the installed matplotlib/pyparsing versions and did not cause any test to fail.

**Issues found (for the authors).**
1. `run_report.json` hashes raw bytes and keys them by absolute path
   (`C:\Users\...`), so the report differs across machines even when the data is
   identical. Suggested fix: key by file name, hash with line endings
   normalized, and add `*.csv text eol=lf` to `.gitattributes`.
2. `README.md` and `requirements.txt` do not state the Python version the project
   was tested on. 3.12 works; 3.14 fails at install.