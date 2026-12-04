"""
Loading and data quality profiling for ALL regions.

Reuses the functions in src/ (Tasks 1-3) and the cleaning rules in palay/.
Run from the project folder:  python profile_all_regions.py
Writes outputs_profiling_all/ and never changes the raw CSV files.
"""
import argparse
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd

import task1_production_loader as task1          # Week 8 Task 1
import task2_price_loader as task2               # Week 8 Task 2
import task3_quality_profiling as task3          # Week 8 Task 3
from common import (BENCHMARK_YEARS, MONTHS, PRICE_VARIETY_KEEP, PRICES_CSV, PRODUCTION_CSV,
                    add_geography_columns, banner, configure_display, file_fingerprint,
                    month_columns, quarter_columns)
from palay import cleaning, config

YEARS = range(config.FIRST_YEAR, config.LAST_YEAR + 1)


def listing(tagged, name):
    """What the file contains, before any cleaning."""
    banner(f"Places in the {name} file (as downloaded)")
    print("Rows by level:", tagged.Level.value_counts().to_dict())
    provinces = tagged[tagged.Level == "Province"]
    print("Province/city names:", provinces.Place.nunique(),
          "| regions:", tagged[tagged.Level == "Region"].Place.nunique())
    print("\nProvinces and cities listed per region:")
    print(provinces.groupby("Region").Place.nunique().to_string())
    twice = provinces[provinces.Place.duplicated(keep=False)]
    print("\nListed more than once:" if len(twice) else "\nNo province is listed twice.")
    if len(twice):
        print(twice.groupby("Place").Region.apply(lambda r: " | ".join(r)).to_string())


def cleaned_wide(raw, kind):
    """Apply the pipeline's cleaning rules, then restore the Week 8 wide layout."""
    long, report = cleaning.clean(raw, kind)
    if kind == "production":
        long["column"] = long.year.astype(str) + " Quarter " + long.quarter.astype(str)
        order = quarter_columns(raw, YEARS)
    else:
        long["column"] = long.year.astype(str) + " " + long.month.map(lambda m: MONTHS[m - 1])
        order = month_columns(raw, YEARS)
    wide = long.pivot(index=["province", "region"], columns="column", values="value")
    wide = wide.reindex(columns=order).reset_index()
    wide = wide.rename(columns={"province": "Place", "region": "Region"})
    wide.insert(2, "Level", "Province")
    return wide, report


def province_table(production, prices):
    """One row per province: missing and zero values in each file."""
    prod = production.set_index("Place")
    price = prices.set_index("Place")
    quarters = quarter_columns(prod, YEARS)
    months = month_columns(price, YEARS)
    bench = month_columns(price, BENCHMARK_YEARS)
    table = pd.DataFrame({
        "region": prod.Region,
        "production_missing_pct": prod[quarters].isna().mean(axis=1) * 100,
        "production_zero_quarters": prod[quarters].eq(0).sum(axis=1),
        "price_missing_pct": price[months].isna().mean(axis=1) * 100,
        "price_missing_pct_benchmark": price[bench].isna().mean(axis=1) * 100,
    })
    return table.round(1).sort_values("price_missing_pct", ascending=False)


def match_by_region(production, prices):
    """Province-quarters (2014-2025) that have both production and a price."""
    prod = production.set_index("Place")
    price = prices.set_index("Place")
    rows = []
    for year in YEARS:
        for quarter in (1, 2, 3, 4):
            months = [f"{year} {m}" for m in MONTHS[3 * quarter - 3:3 * quarter]]
            has_price = price[months].notna().any(axis=1).reindex(prod.index, fill_value=False)
            has_prod = prod[f"{year} Quarter {quarter}"].notna()
            rows.append(pd.DataFrame({
                "region": prod.Region, "province": prod.index,
                "year": year, "both": (has_prod & has_price).values}))
    cells = pd.concat(rows, ignore_index=True)
    with_price = price.index[price[month_columns(price, YEARS)].notna().any(axis=1)]
    cells["has_any_price"] = cells.province.isin(with_price)
    table = pd.DataFrame({
        "provinces": cells.groupby("region").province.nunique(),
        "match_pct_all": cells.groupby("region").both.mean() * 100,
        "match_pct_with_price_data": cells[cells.has_any_price].groupby("region").both.mean() * 100,
    }).round(1)
    return table, cells


def profile(production_path, price_path, out):
    configure_display()
    hashes = {p: file_fingerprint(p) for p in (production_path, price_path)}

    # ---- Part 1: loading (Tasks 1 and 2) ----
    banner("PART 1 of 3 - LOADING, ALL REGIONS")
    production_raw = task1.load_production(production_path)
    task1.profile_dataframe(production_raw, "PRODUCTION")
    prices_raw = task2.load_prices(price_path)
    task1.profile_dataframe(prices_raw, "FARMGATE PRICES")
    production_tagged = add_geography_columns(production_raw)
    prices_tagged = add_geography_columns(prices_raw)
    listing(production_tagged, "production")
    listing(prices_tagged[prices_tagged.Commodity.str.contains(PRICE_VARIETY_KEEP)], "price")
    task2.inspect_commodities(prices_tagged)

    # ---- Part 2: quality of the files as downloaded ----
    banner("PART 2 of 3 - DATA QUALITY AS DOWNLOADED (study years only)")
    quarters = quarter_columns(production_raw, YEARS)
    months = month_columns(prices_raw, YEARS)
    task3.missing_value_report(production_raw[quarters], "PRODUCTION, 2014-2025 quarters")
    task3.missing_value_report(prices_raw[months], "PRICES, 2014-2025 months (includes Fancy)")
    zeros = production_tagged[production_tagged.Level == "Province"].copy()
    zeros["zero_quarters"] = zeros[quarters].eq(0).sum(axis=1)
    banner("Production zeros as downloaded, 2014-2025 (zero is not the same as missing)")
    print(zeros.loc[zeros.zero_quarters > 0, ["Place", "Region", "zero_quarters"]]
          .to_string(index=False))

    # ---- Part 3: quality after the cleaning rules ----
    banner("PART 3 of 3 - DATA QUALITY AFTER CLEANING RULES")
    production, production_report = cleaned_wide(production_raw, "production")
    prices, price_report = cleaned_wide(prices_raw, "price")
    for name, report in (("production", production_report), ("price", price_report)):
        for key in ("listed_under_two_regions", "combined_boundaries",
                    "zero_quarters_treated_as_missing"):
            if report.get(key):
                print(f"{name}: {key} = {report[key]}")

    table = province_table(production, prices)
    empty = sorted(table.index[table.price_missing_pct == 100])
    task3.check_batanes(prices, production)
    task3.check_bulacan_2025(prices, production)
    print("  Note: run_pipeline.py later estimates these prices and marks them as estimates.")
    task3.check_zero_values(production, prices)
    task3.check_province_keys(production, prices)

    regions, cells = match_by_region(production, prices)
    banner("Match rate by region, all quarters 2014-2025")
    print(regions.to_string())

    banner("SUMMARY - ALL REGIONS")
    usable = table[table.price_missing_pct < 100]
    print(f"1. Provinces/cities after cleaning: {len(table)} in {table.region.nunique()} regions.")
    print(f"2. No price data at all ({len(empty)}): {', '.join(empty)}.")
    print(f"3. Provinces with some price data: {len(usable)}; average missing months "
          f"{usable.price_missing_pct.mean():.1f}% (benchmark years "
          f"{usable.price_missing_pct_benchmark.mean():.1f}%).")
    print(f"4. More than half of months missing: {int((usable.price_missing_pct > 50).sum())} "
          "provinces:")
    print(usable.loc[usable.price_missing_pct > 50, ["region", "price_missing_pct"]].to_string())
    print(f"5. Match rate: {cells.both.mean() * 100:.1f}% of all province-quarters; "
          f"{cells[cells.has_any_price].both.mean() * 100:.1f}% for provinces with price data. "
          "(A quarter counts if at least one month has a price.)")
    print(f"6. Production values still missing: "
          f"{int(production[quarters].isna().sum().sum())} of "
          f"{production[quarters].size} province-quarters.")

    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "quality_by_province.csv", index_label="province", encoding="utf-8-sig")
    regions.to_csv(out / "match_rate_by_region.csv", encoding="utf-8-sig")

    unchanged = all(file_fingerprint(p) == digest for p, digest in hashes.items())
    banner("Raw file integrity")
    print("Raw CSV files unchanged after run:", unchanged)
    if not unchanged:
        raise RuntimeError("A raw file changed during profiling")


class Tee(io.TextIOBase):
    """Print to the screen and keep a copy for the report file."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for stream in self.streams:
            stream.write(text)
        return len(text)


def main():
    parser = argparse.ArgumentParser(description="Profile the all-region PSA files.")
    parser.add_argument("--production", type=Path, default=PRODUCTION_CSV)
    parser.add_argument("--price", type=Path, default=PRICES_CSV)
    parser.add_argument("--out", type=Path, default=ROOT / "outputs_profiling_all")
    args = parser.parse_args()
    copy = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.stdout, copy)):
        profile(args.production, args.price, args.out)
    (args.out / "profiling_report.txt").write_text(copy.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
