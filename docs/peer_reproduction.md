# Peer Reproduction Verification Log

## 1. Environment & Clone Details
- **Repository:** `https://github.com/gillianmaxine18/-DSA4153-Final-Project`
- **Branch Verified:** `main`
- **Commit Hash Tested:** `<INSERT_FINAL_MAIN_COMMIT_HASH>`
- **Tester:** `<TEAMMATE_NAME>` (fresh directory clone)
- **Python Version:** `<INSERT_PYTHON_VERSION>`

## 2. Reproduction Commands Executed
```bash
git clone [https://github.com/gillianmaxine18/-DSA4153-Final-Project.git](https://github.com/gillianmaxine18/-DSA4153-Final-Project.git) palay-repro-test
cd palay-repro-test
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -v
python run_pipeline.py
```

## 3. Verification Checklist
- [ ] Fresh virtual environment installed all pinned dependencies with zero conflicts.
- [ ] `pytest -v` passed all automated tests with 0 failures.
- [ ] `python run_pipeline.py` regenerated all artifacts in `outputs/` cleanly.
- [ ] `outputs/run_report.json`, `outputs/q3_summary.csv`, and `outputs/match_rate_by_region.csv` matched expected baseline metrics.
