"""
Task 3 - Data Quality & Anomaly Profiling Module
Primary Programmer: Kaycelyn Tigas

Programmatic quality checks for both datasets: missing values, the known
anomalies (Batanes prices, Bulacan 2025), province-key matching, and a
preliminary completeness / match rate.
Run alone:  python src/task3_quality_profiling.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
from common import (BENCHMARK_YEARS, DROPPED_PROVINCE, MONTH_TO_QUARTER,
                    MONTHS, add_geography_columns, banner, configure_display,
                    month_columns, quarter_columns)
from task1_production_loader import filter_target_regions_and_years, load_production
from task2_price_loader import load_prices, select_other_variety


# ---------------------------------------------------------------------------
# 1. Missing values
# ---------------------------------------------------------------------------
def missing_value_report(df, name):
    """Print df.isnull().sum() (only columns that have gaps, to keep it short)."""
    banner(f"Task 3: Missing values - {name}")
    nulls = df.isnull().sum()
    print(f"Total missing cells: {int(nulls.sum())} of {df.size} "
          f"({nulls.sum() / df.size * 100:.1f}%)")
    with_gaps = nulls[nulls > 0]
    if with_gaps.empty:
        print("df.isnull().sum(): no missing values in any column.")
    else:
        print(f"df.isnull().sum() - {len(with_gaps)} of {len(nulls)} columns have gaps "
              f"(showing the {min(10, len(with_gaps))} with the most):")
        print(with_gaps.sort_values(ascending=False).head(10).to_string())
    return nulls


def missing_by_province(prices_selected):
    """Share of benchmark-year monthly prices that are missing, per province."""
    provinces = prices_selected[prices_selected["Level"] == "Province"]
    months = month_columns(provinces, BENCHMARK_YEARS)
    rates = provinces.set_index("Place")[months].isna().mean(axis=1) * 100
    return rates.round(1).sort_values(ascending=False)


# ---------------------------------------------------------------------------
# 2. Known anomalies
# ---------------------------------------------------------------------------
def check_batanes(prices_selected, production):
    """Confirm there is zero usable price data for Batanes."""
    banner("Task 3: Anomaly 1 - Batanes")
    row = prices_selected[prices_selected["Place"] == DROPPED_PROVINCE]
    months = month_columns(prices_selected, range(2014, 2026))
    if row.empty:
        print("Batanes row not found in price data.")
        return False
    usable = int(row[months].notna().sum().sum())
    total = len(months)
    print(f"Batanes monthly prices with a value: {usable} of {total} (2014-2025)")
    confirmed = usable == 0
    print("Zero usable price data confirmed ->", "YES, drop Batanes" if confirmed
          else "NO, price data exists; review the decision")

    prod = production[production["Place"] == DROPPED_PROVINCE]
    qcols = quarter_columns(prod, BENCHMARK_YEARS)
    if not prod.empty:
        zeros = int((prod[qcols] == 0).sum().sum())
        print(f"Batanes production exists ({int(prod[qcols].notna().sum().sum())} quarters) "
              f"with {zeros} zero-value quarter(s), but it cannot be joined to a price.")
    return confirmed


def check_bulacan_2025(prices_selected, production):
    """Check missingness and zero values for Bulacan in 2025."""
    banner("Task 3: Anomaly 2 - Bulacan 2025")
    price = prices_selected[prices_selected["Place"] == "Bulacan"]
    cols = month_columns(price, [2025])
    values = price[cols].iloc[0]
    print(f"Price: {int(values.isna().sum())} of {len(cols)} months are missing (NaN), "
          f"{int((values == 0).sum())} months are zero.")
    if values.isna().all():
        print("  -> All 2025 prices are MISSING, not zero. Keep as NaN; never fill with 0.")

    prod = production[production["Place"] == "Bulacan"]
    qcols = quarter_columns(prod, [2025])
    pvals = prod[qcols].iloc[0]
    print(f"Production: {int(pvals.isna().sum())} of {len(qcols)} quarters are missing, "
          f"{int((pvals == 0).sum())} are zero.")
    print("  2025 quarterly production (MT):", pvals.round(0).to_dict())
    print("  -> Production is reported but price is not: Bulacan 2025 cannot be joined.")


def check_zero_values(production, prices_selected):
    """Zero is not the same as missing; list every zero so it is not silently used."""
    banner("Task 3: Zero-value check")
    qcols = quarter_columns(production, BENCHMARK_YEARS)
    prov = production[production["Level"] == "Province"]
    zeros = [(r["Place"], c) for _, r in prov.iterrows() for c in qcols if r[c] == 0]
    print(f"Production zeros (benchmark quarters): {len(zeros)}")
    for place, col in zeros:
        print(f"  {place} - {col}")
    mcols = month_columns(prices_selected, BENCHMARK_YEARS)
    price_zeros = int((prices_selected[mcols] == 0).sum().sum())
    print(f"Price zeros (benchmark months): {price_zeros}")


# ---------------------------------------------------------------------------
# 3. Key matching and completeness
# ---------------------------------------------------------------------------
def check_province_keys(production, prices_selected):
    banner("Task 3: Province-name key match (integration key)")
    prod_names = set(production.loc[production["Level"] == "Province", "Place"])
    price_names = set(prices_selected.loc[prices_selected["Level"] == "Province", "Place"])
    print(f"Provinces in production: {len(prod_names)} | in prices: {len(price_names)}")
    print("In production only:", sorted(prod_names - price_names) or "none")
    print("In prices only    :", sorted(price_names - prod_names) or "none")
    print("Keys match exactly ->", prod_names == price_names)
    return prod_names & price_names


def preliminary_quarterly_prices(prices_selected):
    """
    PREVIEW ONLY: average monthly prices into quarters (NaN months ignored).
    A quarter has a price if at least 1 of its 3 months has a value.
    The full cleaning step is a later milestone (Week 10).
    """
    provinces = prices_selected[prices_selected["Level"] == "Province"]
    out = {}
    for year in BENCHMARK_YEARS:
        for quarter in (1, 2, 3, 4):
            cols = [f"{year} {m}" for m in MONTHS if MONTH_TO_QUARTER[m] == quarter]
            out[f"{year} Quarter {quarter}"] = provinces[cols].mean(axis=1, skipna=True).values
    result = pd.DataFrame(out)
    result.insert(0, "Place", provinces["Place"].values)
    return result.set_index("Place")


def completeness_match_rate(production, prices_selected):
    """Share of province-quarter cells that have BOTH production and a price."""
    banner("Task 3: Preliminary completeness / match rate (benchmark quarters)")
    prod = production[production["Level"] == "Province"].set_index("Place")
    qcols = quarter_columns(prod, BENCHMARK_YEARS)
    price_q = preliminary_quarterly_prices(prices_selected)

    shared = [p for p in prod.index if p in price_q.index]
    has_prod = prod.loc[shared, qcols].notna()
    has_price = price_q.loc[shared, qcols].notna()
    both = has_prod & has_price

    def rate(frame):
        return frame.values.sum() / frame.size * 100

    print(f"All {len(shared)} shared provinces x {len(qcols)} quarters = {both.size} cells")
    print(f"  Production present : {rate(has_prod):.1f}%")
    print(f"  Price present      : {rate(has_price):.1f}%")
    print(f"  BOTH (match rate)  : {rate(both):.1f}%")

    usable = [p for p in shared if p != DROPPED_PROVINCE]
    both_u = both.loc[usable]
    print(f"\nAfter dropping {DROPPED_PROVINCE}: {len(usable)} provinces x {len(qcols)} "
          f"quarters = {both_u.size} cells")
    print(f"  BOTH (match rate)  : {rate(both_u):.1f}%")

    print("\nMatch rate by benchmark year (after dropping Batanes):")
    for year in BENCHMARK_YEARS:
        ycols = [c for c in qcols if c.startswith(str(year))]
        print(f"  {year}: {rate(both_u[ycols]):.1f}%")

    print("\nUsable provinces missing most pairs (cells without both values):")
    gaps = (~both_u).sum(axis=1)
    gaps = gaps[gaps > 0].sort_values(ascending=False)
    print(gaps.to_string() if len(gaps) else "none")
    return both_u


def print_summary(prices_selected, production):
    banner("Task 3: SUMMARY OF INITIAL DATA QUALITY FINDINGS")
    rates = missing_by_province(prices_selected)
    usable_rates = rates.drop(DROPPED_PROVINCE, errors="ignore")
    print(f"1. Price missing rate by province (benchmark months), worst first:")
    print(rates.head(6).to_string())
    print(f"   Average missing rate for the {len(usable_rates)} usable provinces: "
          f"{usable_rates.mean():.1f}% (proposal: ~10%)")
    print("2. Batanes has no usable price data -> excluded.")
    print("3. Bulacan has no 2025 prices (missing, not zero) -> 2025 comparisons")
    print("   for Bulacan must stay NaN.")
    print("4. '..' in the PSA files is read as NaN, so no missing value becomes 0.")
    print("5. Production file has no missing cells; zero values are listed above.")
    worst = usable_rates.head(3).index.tolist()
    print(f"6. Largest price gaps among usable provinces: {', '.join(worst)}; "
          "check Q3 stability there.")


def run():
    configure_display()
    production_raw = load_production()
    prices_raw = load_prices()

    missing_value_report(production_raw, "PRODUCTION (raw)")
    missing_value_report(prices_raw, "FARMGATE PRICES (raw, includes Fancy)")

    production = filter_target_regions_and_years(production_raw)
    prices = select_other_variety(add_geography_columns(prices_raw))

    banner("Task 3: Missing price rate by province (Other Variety, benchmark months)")
    print(missing_by_province(prices).to_string())

    check_batanes(prices, production)
    check_bulacan_2025(prices, production)
    check_zero_values(production, prices)
    check_province_keys(production, prices)
    completeness_match_rate(production, prices)
    print_summary(prices, production)


if __name__ == "__main__":
    run()
