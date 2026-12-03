import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from make_synthetic import write
from palay import analysis, cleaning, validation
from run_pipeline import run


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    folder = tmp_path_factory.mktemp("synthetic")
    production, price = write(folder)
    report, tables = run(production, price, folder / "out")
    return report, tables, folder / "out"


def test_special_characters():
    assert cleaning.clean_name("....Nueva  Ecija a/") == "Nueva Ecija"
    assert cleaning.match_key("Peñablanca") == "penablanca"
    unknown = []
    assert np.isnan(cleaning.to_number("..", unknown)) and not unknown
    assert cleaning.to_number("0", unknown) == 0
    assert cleaning.to_number("1,234.5", unknown) == 1234.5
    assert np.isnan(cleaning.to_number("x", unknown)) and unknown == ["x"]


def test_duplicates(result):
    assert result[0]["price"]["exact_duplicates_removed"] == 144
    rows = pd.DataFrame({"key": ["a", "a"], "year": 2014, "quarter": 1, "month": 1,
                         "value": [1.0, 2.0]})
    with pytest.raises(ValueError):
        cleaning.drop_duplicates(rows, {})


def test_batanes_dropped_only_from_price(result):
    report, tables, _ = result
    assert report["provinces_dropped_no_price"] == ["Batanes"]
    joined = tables["clean_quarterly_joined"]
    batanes = joined[joined.province == "Batanes"]
    assert batanes.production.notna().all() and batanes.price.isna().all()


def test_bulacan_2025_imputed_and_flagged(result):
    joined = result[1]["clean_quarterly_joined"]
    rows = joined[(joined.province == "Bulacan") & (joined.year == 2025)]
    assert len(rows) == 4 and rows.price.notna().all() and rows.price_imputed.all()
    observed = result[1]["q3_yearly_flags"]
    mask = ((observed.run == "observed only") & (observed.province == "Bulacan")
            & (observed.year == 2025))
    assert not mask.any()
    assert not result[1]["imputation_backtest"].empty
    assert not result[1]["imputation_alternative"].empty


def test_short_history_stays_missing():
    table = pd.DataFrame({"key": "a", "province": "A", "region": "R",
                          "year": range(2014, 2019), "quarter": 1,
                          "value": [1, 2, 3, 4, np.nan]})
    filled, log = validation.impute(table)
    assert filled.value.isna().sum() == 1 and log.status.str.contains("history").all()


def test_imputation_is_repeatable():
    table = pd.DataFrame({"key": "a", "province": "A", "region": "R",
                          "year": range(2014, 2024), "quarter": 1,
                          "value": [10, 11, 10.5, 12, 13, 12.5, 14, 15, 14.5, np.nan]})
    first, second = validation.impute(table)[0], validation.impute(table)[0]
    pd.testing.assert_frame_equal(first, second)


def test_annualized_growth():
    out = analysis.annualized(pd.Series([121.0]), pd.Series([100.0]), 2)
    assert out.iloc[0] == pytest.approx(0.10)


def test_outputs_exist(result):
    out = result[2]
    for name in ["q1_price_change.csv", "q2_correlation.csv", "q3_summary.csv",
                 "pattern_check.csv", "price_trends.png", "growth_scatter.png",
                 "flag_ranking.png", "run_report.json"]:
        assert (out / name).stat().st_size > 0
    assert len(result[1]["pattern_check"]) == 5
    assert result[0]["unmatched_provinces"]["price_only"] == []


def _long(rows):
    return pd.DataFrame(rows, columns=["key", "province", "region", "year", "quarter",
                                       "month", "value"])


def test_long_zero_runs_are_missing_but_seasonal_zeros_stay():
    rows = [("a", "A", "R", 2014 + i // 4, i % 4 + 1, 0, 0.0 if i < 8 else 5.0)
            for i in range(12)]
    rows += [("b", "B", "R", 2014 + i // 4, i % 4 + 1, 0, 0.0 if i % 4 < 2 else 5.0)
             for i in range(12)]
    out = cleaning.mark_not_reported(_long(rows), {})
    assert out[out.key == "a"].value.isna().sum() == 8
    assert out[out.key == "b"].value.eq(0).sum() == 6


def test_province_listed_under_two_regions():
    rows = [("a", "A", "OLD", 2023, 1, 0, 10.0), ("a", "A", "NEW", 2023, 1, 0, np.nan),
            ("a", "A", "OLD", 2025, 1, 0, 0.0), ("a", "A", "NEW", 2025, 1, 0, 12.0)]
    out = cleaning.drop_duplicates(_long(rows), {})
    assert list(out.sort_values("year").value) == [10.0, 12.0]
    assert set(out.region) == {"NEW"}


def test_divided_province_is_added_up():
    south, north = "maguindanao del sur", "maguindanao del norte"
    rows = [(south, "S", "R", 2023, 1, 0, 100.0), (north, "N", "R", 2023, 1, 0, np.nan),
            (south, "S", "R", 2024, 1, 0, 60.0), (north, "N", "R", 2024, 1, 0, 45.0),
            (south, "S", "R", 2025, 1, 0, 61.0), (north, "N", "R", 2025, 1, 0, np.nan)]
    out = cleaning.combine_boundaries(_long(rows), "production", {}).sort_values("year")
    assert set(out.province) == {"Maguindanao"}
    assert list(out.value[:2]) == [100.0, 105.0] and np.isnan(out.value.iloc[2])


def test_footnote_after_bracket():
    assert cleaning.clean_name("..REGION (BARMM)d/") == "REGION (BARMM)"


def test_real_zero_survives_an_empty_second_row():
    rows = [("a", "A", "DATA", 2024, 1, 0, 5.0), ("a", "A", "EMPTY", 2024, 1, 0, np.nan),
            ("a", "A", "EMPTY", 2024, 2, 0, np.nan), ("a", "A", "DATA", 2024, 2, 0, 0.0)]
    out = cleaning.drop_duplicates(_long(rows), {}).sort_values("quarter")
    assert list(out.value) == [5.0, 0.0]


def test_rtl_before_after_uses_pre_and_post_benchmark_years():
    from palay import policy
    rows = [("a", "A", "R", y, p) for y, p in [(2014, 10.0), (2017, 12.0), (2020, 18.0), (2023, 20.0), (2025, 22.0)]]
    panel = pd.DataFrame(rows, columns=["key", "province", "region", "year", "price"])
    out = policy.region_summary(panel).set_index("group").loc["NATIONWIDE"]
    assert out.median_pre_2019_php_kg == 11.0 and out.median_post_2019_php_kg == 20.0
    assert out.provinces_higher_after == 1 and round(out.median_change_2017_to_2020_pct, 1) == 50.0
