"""
inspection_script.py
Task 4: integrates the Task 1-3 modules into one runnable script
and maps every variable to the three analytical questions.
"""

import sys
from pathlib import Path

# Make the 'src' folder importable no matter where the script is launched from.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from common import (BENCHMARK_YEARS, PRICES_CSV, PRODUCTION_CSV, PROJECT_ROOT,
                    add_geography_columns, banner, configure_display,
                    file_fingerprint)
import task1_production_loader as task1
import task2_price_loader as task2
import task3_quality_profiling as task3

QUESTIONS = {
    "Q1": "Which provinces had the largest annualized changes in palay farmgate "
          "prices across the benchmark years?",
    "Q2": "Do provinces with stronger production growth show weaker price growth?",
    "Q3": "Which provinces repeatedly combine high production with low prices, "
          "and how stable is the pattern?",
}

VARIABLE_MAP = [
    # (dataset, variable, role, Q1, Q2, Q3)
    ("Production", "Geolocation -> Place", "Province key for the join", "Yes", "Yes", "Yes"),
    ("Production", "YYYY Quarter N", "Year/quarter key for the join", "-", "Yes", "Yes"),
    ("Production", "Volume (metric tons)", "Production growth / high-production flag", "-", "Yes", "Yes"),
    ("Prices", "Geolocation -> Place", "Province key for the join", "Yes", "Yes", "Yes"),
    ("Prices", "YYYY Month", "Averaged to quarters (PHP/kg)", "Yes", "Yes", "Yes"),
    ("Prices", "Price (PHP per kg)", "Annualized price change / low-price flag", "Yes", "Yes", "Yes"),
    ("Prices", "Commodity", "Filter to 'Other Variety'", "Yes", "Yes", "Yes"),
]


def print_project_header():
    banner("PALAY PRODUCTION vs FARMGATE PRICE - WEEK 8 INITIAL INSPECTION")
    print("Study Group 2 | Regions I, II, III (Luzon) | Benchmark years:",
          ", ".join(str(y) for y in BENCHMARK_YEARS))
    print("Project folder :", PROJECT_ROOT.name)
    print("Production CSV :", PRODUCTION_CSV.relative_to(PROJECT_ROOT))
    print("Prices CSV     :", PRICES_CSV.relative_to(PROJECT_ROOT))
    print("\nAnalytical questions:")
    for key, text in QUESTIONS.items():
        print(f"  {key}. {text}")


def print_variable_map():
    banner("VARIABLE-TO-QUESTION MAP")
    header = f"{'Dataset':<11}{'Variable':<24}{'Used for':<46}{'Q1':<5}{'Q2':<5}{'Q3':<4}"
    print(header)
    print("-" * len(header))
    for dataset, variable, role, q1, q2, q3 in VARIABLE_MAP:
        print(f"{dataset:<11}{variable:<24}{role:<46}{q1:<5}{q2:<5}{q3:<4}")
    print("\nIntegration keys: Province name + Quarter/Year (monthly prices become quarterly averages).")


def main():
    configure_display()
    raw_hashes = {path: file_fingerprint(path) for path in (PRODUCTION_CSV, PRICES_CSV)}

    print_project_header()

    # ---- Task 1: Production volume ----
    banner("PART 1 of 4 - PRODUCTION VOLUME (Task 1)")
    production_raw = task1.load_production()
    task1.profile_dataframe(production_raw, "PRODUCTION")
    production = task1.filter_target_regions_and_years(production_raw)
    task1.verify_filter(production)
    task1.document_question_links()

    # ---- Task 2: Farmgate prices ----
    banner("PART 2 of 4 - FARMGATE PRICES (Task 2)")
    prices_raw = task2.load_prices()
    task1.profile_dataframe(prices_raw, "FARMGATE PRICES")
    prices_tagged = add_geography_columns(prices_raw)
    task2.inspect_commodities(prices_tagged)
    prices = task2.select_other_variety(prices_tagged)
    task2.document_question_links()

    # ---- Task 3: Quality and anomalies ----
    banner("PART 3 of 4 - DATA QUALITY & ANOMALIES (Task 3)")
    task3.missing_value_report(production_raw, "PRODUCTION (raw)")
    task3.missing_value_report(prices_raw, "FARMGATE PRICES (raw, includes Fancy)")
    task3.check_batanes(prices, production)
    task3.check_bulacan_2025(prices, production)
    task3.check_zero_values(production, prices)
    task3.check_province_keys(production, prices)
    task3.completeness_match_rate(production, prices)
    task3.print_summary(prices, production)

    # ---- Task 4: Mapping and integrity ----
    banner("PART 4 of 4 - VARIABLE MAPPING & INTEGRITY (Task 4)")
    print_variable_map()
    unchanged = all(file_fingerprint(path) == digest for path, digest in raw_hashes.items())
    print("\nRaw CSV files unchanged after run:", unchanged)
    print("\nPlanned next steps (not yet implemented): quarterly averaging (Wk 10), annualized")
    print("price change & rank correlation (Wk 11), yearly thresholds (Wk 12), charts (Wk 15).")
    banner("INSPECTION COMPLETE - no errors")


if __name__ == "__main__":
    main()
