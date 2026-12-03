"""Unit and data-integrity tests for acquisition and cleaning modules (F4 & F6)."""

from pathlib import Path
import importlib
import pandas as pd
import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_modules_import_cleanly():
    acq = importlib.import_module("palay.acquisition")
    cln = importlib.import_module("palay.cleaning")
    assert acq is not None
    assert cln is not None


def test_reference_tables_exist_and_non_empty():
    aliases_path = ROOT / "palay" / "aliases.csv"
    boundaries_path = ROOT / "palay" / "boundaries.csv"
    assert aliases_path.exists(), "Missing palay/aliases.csv"
    assert boundaries_path.exists(), "Missing palay/boundaries.csv"

    aliases = pd.read_csv(aliases_path)
    boundaries = pd.read_csv(boundaries_path)
    assert len(aliases) > 0
    assert len(boundaries) > 0


def test_raw_datasets_present_and_readable():
    prod_path = ROOT / "data" / "production_all.csv"
    price_path = ROOT / "data" / "prices_all.csv"
    assert prod_path.exists(), "Missing data/production_all.csv"
    assert price_path.exists(), "Missing data/prices_all.csv"

    prod = pd.read_csv(prod_path)
    price = pd.read_csv(price_path)
    assert len(prod) > 100
    assert len(price) > 100


def test_batanes_excluded_or_unimputed_in_joined_output():
    joined_path = ROOT / "outputs" / "clean_quarterly_joined.csv"
    if not joined_path.exists():
        pytest.skip("outputs/clean_quarterly_joined.csv not yet generated")

    df = pd.read_csv(joined_path)
    prov_col = next((c for c in df.columns if "prov" in c.lower()), None)
    price_col = next((c for c in df.columns if "price" in c.lower()), None)
    assert prov_col is not None and price_col is not None

    batanes = df[df[prov_col].astype(str).str.contains("Batanes", case=False, na=False)]
    if len(batanes) > 0:
        assert batanes[price_col].notna().sum() == 0, "Batanes must not have fabricated farmgate prices"


def test_no_duplicate_province_year_quarter_keys():
    joined_path = ROOT / "outputs" / "clean_quarterly_joined.csv"
    if not joined_path.exists():
        pytest.skip("outputs/clean_quarterly_joined.csv not yet generated")

    df = pd.read_csv(joined_path)
    key_cols = [c for c in df.columns if any(k in c.lower() for k in ("prov", "year", "quarter"))]
    if len(key_cols) >= 3:
        dupes = df.duplicated(subset=key_cols[:3]).sum()
        assert dupes == 0, f"Found {dupes} duplicate keys on {key_cols[:3]}"
