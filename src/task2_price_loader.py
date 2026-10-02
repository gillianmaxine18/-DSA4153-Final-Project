"""
Task 2 - Farmgate Price Data Loading & Profiling Module
-- Loads the raw Farmgate Prices CSV (read-only), profiles it, inspects
commodity types and selects the 'Other Variety' palay.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
from common import (BENCHMARK_YEARS, PRICE_VARIETY_DROP, PRICE_VARIETY_KEEP,
                    PRICES_CSV, TARGET_REGIONS, add_geography_columns, banner,
                    configure_display, file_fingerprint, month_columns,
                    read_psa_csv)
from task1_production_loader import profile_dataframe


def load_prices(path=PRICES_CSV):
    """Load the raw price CSV. '..' becomes NaN (missing). Source is not modified."""
    return read_psa_csv(path)


def inspect_commodities(df):
    """Show the commodity types and their missing-data rates."""
    banner("Task 2: Commodity inspection")
    all_months = month_columns(df, range(2014, 2026))
    bench_months = month_columns(df, BENCHMARK_YEARS)

    print("Unique commodities:")
    for name in df["Commodity"].unique():
        print("  -", name)

    rows = []
    for name, group in df.groupby("Commodity"):
        rows.append({
            "Commodity": name,
            "Rows": len(group),
            "Missing % (2014-2025)": round(float(group[all_months].isna().mean().mean()) * 100, 1),
            "Missing % (benchmark yrs)": round(float(group[bench_months].isna().mean().mean()) * 100, 1),
        })
    summary = pd.DataFrame(rows)
    print("\nMissing-data rate by commodity (share of monthly cells that are empty):")
    print(summary.to_string(index=False))

    fancy_rate = float(summary.loc[summary["Commodity"].str.contains(PRICE_VARIETY_DROP),
                                   "Missing % (2014-2025)"].iloc[0])
    verdict = "CONFIRMED" if abs(fancy_rate - 94.0) <= 2.0 else "DIFFERS FROM PROPOSAL"
    print(f"\n'{PRICE_VARIETY_DROP}' is {fancy_rate}% missing (proposal: ~94%) -> {verdict}.")
    print(f"Decision: exclude '{PRICE_VARIETY_DROP}', analyse '{PRICE_VARIETY_KEEP}' only.")
    return summary


def select_other_variety(df):
    """Keep only the 'Other Variety, dry' price rows (returns a new dataframe)."""
    banner("Task 2: Selecting the analysis variety")
    mask = df["Commodity"].str.contains(PRICE_VARIETY_KEEP)
    selected = df[mask].copy()
    print(f"Selected '{PRICE_VARIETY_KEEP}': {len(selected)} rows kept, "
          f"{int((~mask).sum())} '{PRICE_VARIETY_DROP}' rows excluded.")

    bench = month_columns(selected, BENCHMARK_YEARS)
    keep_cols = ["Geolocation", "Commodity", "Place", "Level", "Region"] + bench
    selected = selected[keep_cols]
    print(f"Benchmark month columns: {len(bench)} of {len(BENCHMARK_YEARS) * 12}")

    provinces = selected[selected["Level"] == "Province"]
    print(f"Province rows: {len(provinces)}")
    for region in TARGET_REGIONS:
        names = provinces.loc[provinces["Region"] == region, "Place"].tolist()
        print(f"  {region}: {len(names)} -> {names}")
    return selected


def document_question_links():
    banner("Task 2: How price variables connect to the questions")
    print("Geolocation / Place        -> integration key (province name).")
    print("'YYYY Month' (PHP per kg)  -> averaged into quarters to join with production.")
    print("                           -> Q1: annualized price change across 2014, 2017,")
    print("                              2020, 2023, 2025 per province.")
    print("                           -> Q2: price growth, paired with production growth.")
    print("                           -> Q3: yearly 'low price' threshold, e.g. bottom")
    print("                              quartile among provinces for each benchmark year.")
    print("Commodity                  -> filter to 'Other Variety' (Fancy is unusable).")


def run():
    configure_display()
    before = file_fingerprint(PRICES_CSV)

    raw = load_prices()
    profile_dataframe(raw, "FARMGATE PRICES")

    tagged = add_geography_columns(raw)
    inspect_commodities(tagged)
    selected = select_other_variety(tagged)
    document_question_links()

    after = file_fingerprint(PRICES_CSV)
    banner("Task 2: Raw file integrity")
    print("Raw CSV unchanged:", before == after)
    return raw, selected


if __name__ == "__main__":
    run()
