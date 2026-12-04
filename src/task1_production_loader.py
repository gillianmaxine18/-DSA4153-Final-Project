"""
Task 1 - Production Volume Data Loading & Profiling Module:
Loads the raw Palay production CSV (read-only), profiles it, and verifies
that all regions and the benchmark years are present.
Run alone:  python src/task1_production_loader.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
from common import (BENCHMARK_YEARS, PRODUCTION_CSV,
                    add_geography_columns, banner, configure_display,
                    file_fingerprint, quarter_columns, read_psa_csv)


def load_production(path=PRODUCTION_CSV):
    """Load the raw production CSV. The source file is never modified."""
    return read_psa_csv(path)


def profile_dataframe(df, name):
    """Print shape, info(), dtypes and head() as required by Week 8."""
    banner(f"{name}: df.shape")
    print(df.shape, f"-> {df.shape[0]} rows x {df.shape[1]} columns")

    banner(f"{name}: df.info()")
    df.info()

    banner(f"{name}: df.dtypes (count of each type)")
    print(df.dtypes.value_counts())
    print("\nFirst 3 and last 2 columns and their types:")
    print(df.dtypes.iloc[list(range(3)) + [-2, -1]])

    banner(f"{name}: df.head()")
    print(df.head())


def filter_target_regions_and_years(df):
    """
    Keep all region and province rows and the benchmark-year quarter columns
    (2014, 2017, 2020, 2023, 2025 -> Q1 to Q4 each = 20 columns).
    Returns a NEW dataframe; the loaded one is left untouched.
    """
    df = add_geography_columns(df)
    df = df[df["Level"] != "National"]
    keep = ["Ecosystem/Croptype", "Geolocation", "Place", "Level", "Region"]
    return df[keep + quarter_columns(df, BENCHMARK_YEARS)].copy()


def verify_filter(filtered):
    """Print verification checks for regions, provinces and benchmark columns."""
    banner("Task 1: Verification of all regions and benchmark years")

    qcols = quarter_columns(filtered, BENCHMARK_YEARS)
    expected = len(BENCHMARK_YEARS) * 4
    status = "OK" if len(qcols) == expected else "MISSING COLUMNS"
    print(f"Benchmark quarter columns found: {len(qcols)} of {expected} [{status}]")

    for year in BENCHMARK_YEARS:
        found = [c for c in qcols if c.startswith(str(year))]
        print(f"  {year}: {len(found)} quarters")

    print("\nCrop/ecosystem values present:", filtered["Ecosystem/Croptype"].unique().tolist())

    regions = filtered[filtered["Level"] == "Region"]
    provinces = filtered[filtered["Level"] == "Province"]
    print(f"\nRegion rows: {len(regions)} -> {regions['Place'].tolist()}")
    print(f"Province rows: {len(provinces)}")
    all_regions = filtered["Region"].dropna().unique()
    for region in all_regions:
        names = provinces.loc[provinces["Region"] == region, "Place"].tolist()
        print(f"  {region}: {len(names)} provinces -> {names}")

    # Sanity check: do province volumes add up to the regional total?
    print("\nSanity check - sum of provinces vs region total (all benchmark quarters, MT):")
    for region in all_regions:
        reg_total = regions.loc[regions["Region"] == region, qcols].sum().sum()
        prov_total = provinces.loc[provinces["Region"] == region, qcols].sum().sum()
        diff = abs(reg_total - prov_total)
        print(f"  {region}: region={reg_total:,.0f} | provinces={prov_total:,.0f} | diff={diff:,.0f}")


def document_question_links():
    """How production fields connect to the analytical questions."""
    banner("Task 1: How production variables connect to the questions")
    print("Geolocation / Place  -> integration key (province name) for all questions.")
    print("'YYYY Quarter N'     -> integration key (Quarter/Year) with the price data.")
    print("Production (MT)      -> Q2: production growth, compared with price growth")
    print("                        (rank correlation across provinces).")
    print("                     -> Q3: 'high production' means at or above the median of")
    print("                        the province's region in each benchmark year.")
    print("Q1 uses price data only; production is not needed to rank price changes.")
    print("Note: the file also has Semester and Annual columns; they are left out so")
    print("      nothing is counted twice.")


def run():
    configure_display()
    before = file_fingerprint(PRODUCTION_CSV)

    df = load_production()
    profile_dataframe(df, "PRODUCTION")

    filtered = filter_target_regions_and_years(df)
    verify_filter(filtered)
    document_question_links()

    after = file_fingerprint(PRODUCTION_CSV)
    banner("Task 1: Raw file integrity")
    print("Raw CSV unchanged:", before == after)
    return df, filtered


if __name__ == "__main__":
    run()
