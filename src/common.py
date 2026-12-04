"""
common.py - Shared settings and helpers (used by Tasks 1-4)
Nothing here modifies the raw CSV files. They are only ever READ.
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Relative paths: work on any machine, regardless of where the folder lives.
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PRODUCTION_CSV = DATA_DIR / "production_all.csv"      # all regions
PRICES_CSV = DATA_DIR / "prices_all.csv"              # all regions

sys.path.insert(0, str(PROJECT_ROOT))
from palay import cleaning                            # shared place-name rules

# ---------------------------------------------------------------------------
# Project constants (from 01_Week_8_Proposal.md)
# ---------------------------------------------------------------------------
BENCHMARK_YEARS = [2014, 2017, 2020, 2023, 2025]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_TO_QUARTER = {m: (i // 3) + 1 for i, m in enumerate(MONTHS)}

PRICE_VARIETY_KEEP = "Other Variety"   # variety used for the analysis
PRICE_VARIETY_DROP = "Fancy"           # ~94% missing -> excluded
DROPPED_PROVINCE = "Batanes"           # no usable price data

# PSA exports use ".." for "no data"; treat it as missing, never as zero.
PSA_MISSING = [".."]


def configure_display():
    """Readable console output for wide tables."""
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 8)
    pd.set_option("display.max_colwidth", 45)


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def file_fingerprint(path):
    """SHA-256 of a file; used to prove the raw CSV was not altered."""
    sha = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            sha.update(block)
    return sha.hexdigest()


def read_psa_csv(path):
    """
    Read a PSA OpenSTAT (PxWeb) export WITHOUT altering the file.

    The export has: a title line, a blank line, then a header row, and uses
    ';' as separator. '..' means missing.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Cannot find {path}. Put the CSV files inside the 'data' folder."
        )
    return pd.read_csv(path, sep=";", skiprows=2, na_values=PSA_MISSING,
                       encoding="utf-8-sig")


def add_geography_columns(df):
    """
    Return a COPY with three extra columns derived from 'Geolocation':
      Place      - standardized name, e.g. '....Bulacan' -> 'Bulacan'
      Level      - 'National', 'Region' or 'Province' (includes listed cities)
      Region     - name of the region row above the province
    The original 'Geolocation' column is kept as-is.
    """
    # Tag one commodity at a time: the price file alternates varieties row by row.
    column = "Commodity" if "Commodity" in df.columns else "Ecosystem/Croptype"
    placed = pd.concat([cleaning.label_places(group)
                        for _, group in df.groupby(column, sort=False)]).sort_index()
    out = df.copy()
    out["Place"] = placed.province
    out["Level"] = placed.level.str.title()
    out["Region"] = placed.region
    return out


def quarter_columns(df, years):
    """Column names like '2014 Quarter 1' that exist for the given years."""
    wanted = [f"{y} Quarter {q}" for y in years for q in (1, 2, 3, 4)]
    return [c for c in wanted if c in df.columns]


def month_columns(df, years):
    """Column names like '2014 January' that exist for the given years."""
    wanted = [f"{y} {m}" for y in years for m in MONTHS]
    return [c for c in wanted if c in df.columns]
