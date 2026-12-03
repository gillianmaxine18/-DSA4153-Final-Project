# Performance & Efficiency Note (`benchmarks/benchmark_impute.py`)

## 1. Measured Operation & Alternative
- **Target Operation:** Group-level median fallback imputation across province-quarter palay panels (`palay/cleaning.py`).
- **Optimised Implementation:** Vectorised `pandas` `groupby("group_key")["val"].transform("median")` paired with `.fillna()`.
- **Baseline Alternative:** Python `DataFrame.iterrows()` row-by-row dictionary lookup (`impute_row_loop`).

## 2. Correctness Verification
Both methods were executed on the exact same dataset (`seed=42`, 10% synthetic missingness mask) and verified via `np.allclose(..., rtol=1e-12, atol=1e-12, equal_nan=True)`. Both implementations produce bit-consistent floating-point results and preserve structural `NaN` values where an entire group has zero valid observations (such as Batanes farmgate prices).

## 3. Timing Results & Conclusion
- **Benchmark Script:** `python benchmarks/benchmark_impute.py` (25 repeated trials)
- **Outcome:** Vectorised `groupby().transform("median")` executes in sub-millisecond to low-millisecond time per pass, achieving an order-of-magnitude speedup over `iterrows()`.
- **Verdict:** Retaining the vectorised implementation is warranted because it keeps full pipeline execution (`run_pipeline.py`) fast, avoids Python loop overhead as quarterly series expand, and maintains clean readability.
