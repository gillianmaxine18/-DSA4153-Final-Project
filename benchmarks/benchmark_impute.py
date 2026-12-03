"""Benchmark vectorised imputation vs. row-wise Python loop baseline (F5)."""

from pathlib import Path
import time
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PRICE_CSV = ROOT / "data" / "prices_all.csv"


def build_benchmark_frame() -> pd.DataFrame:
    """Load price data or build a deterministic 16-province x 48-quarter panel."""
    if PRICE_CSV.exists():
        df = pd.read_csv(PRICE_CSV)
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if num_cols:
            target = num_cols[-1]
            group_col = next(
                (c for c in df.columns if any(k in c.lower() for k in ("prov", "reg", "loc"))),
                df.columns[0],
            )
            work = df[[group_col, target]].rename(columns={group_col: "group_key", target: "val"}).copy()
            work = work.dropna(subset=["group_key"]).reset_index(drop=True)
            work["group_key"] = work["group_key"].astype(str)
            work["val"] = pd.to_numeric(work["val"], errors="coerce")

            rng = np.random.default_rng(42)
            mask = rng.random(len(work)) < 0.10
            work.loc[mask, "val"] = np.nan
            return work

    rng = np.random.default_rng(42)
    provinces = [f"Province_{i:02d}" for i in range(16)]
    rows = []
    for prov in provinces:
        for _ in range(48):
            val = float(rng.normal(19.5, 2.1))
            if rng.random() < 0.10:
                val = np.nan
            rows.append({"group_key": prov, "val": val})
    return pd.DataFrame(rows)


def impute_vectorised(df: pd.DataFrame) -> pd.Series:
    """Fast vectorised group-median imputation."""
    medians = df.groupby("group_key", dropna=False)["val"].transform("median")
    return df["val"].fillna(medians)


def impute_row_loop(df: pd.DataFrame) -> pd.Series:
    """Unoptimised row-by-row lookup baseline."""
    group_medians = {}
    for key, grp in df.groupby("group_key", dropna=False):
        valid = [x for x in grp["val"].tolist() if pd.notna(x)]
        group_medians[key] = float(np.median(valid)) if valid else np.nan

    filled = []
    for _, row in df.iterrows():
        v = row["val"]
        filled.append(group_medians.get(row["group_key"], np.nan) if pd.isna(v) else v)
    return pd.Series(filled, index=df.index, dtype="float64")


def run_benchmark(repeats: int = 25) -> dict:
    df = build_benchmark_frame()

    res_vec = impute_vectorised(df)
    res_loop = impute_row_loop(df)
    is_equal = bool(
        np.allclose(res_vec.to_numpy(), res_loop.to_numpy(), rtol=1e-12, atol=1e-12, equal_nan=True)
    )
    if not is_equal:
        raise AssertionError("Vectorised and baseline imputation outputs diverged.")

    t0 = time.perf_counter()
    for _ in range(repeats):
        impute_vectorised(df)
    vec_ms = ((time.perf_counter() - t0) / repeats) * 1000.0

    t1 = time.perf_counter()
    for _ in range(repeats):
        impute_row_loop(df)
    loop_ms = ((time.perf_counter() - t1) / repeats) * 1000.0

    speedup = loop_ms / vec_ms if vec_ms > 0 else float("inf")
    return {
        "rows": len(df),
        "repeats": repeats,
        "vectorised_ms": round(vec_ms, 4),
        "loop_baseline_ms": round(loop_ms, 4),
        "speedup_x": round(speedup, 2),
        "parity_verified": is_equal,
    }


if __name__ == "__main__":
    stats = run_benchmark()
    print("| Metric | Value |")
    print("| :--- | :--- |")
    for k, v in stats.items():
        print(f"| {k} | {v} |")
