"""Run everything: python run_pipeline.py --production FILE.csv --price FILE.csv"""
import argparse
import json
from pathlib import Path

import pandas as pd

from palay import (acquisition, analysis, cleaning, config, integration, policy,
                   validation, visualization)

ROOT = Path(__file__).resolve().parent


def run(production_path, price_path, out_dir="outputs"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    hashes = {str(p): acquisition.sha256(p) for p in (production_path, price_path)}

    # 1-3. Acquire, standardize, de-duplicate
    prod_long, prod_report = cleaning.clean(
        acquisition.load_psa_csv(production_path), "production")
    price_long, price_report = cleaning.clean(acquisition.load_psa_csv(price_path), "price")

    # Missing data: drop only provinces with nothing, then bootstrap with flags
    production = prod_long.drop(columns="month")
    quarterly = validation.to_quarterly(price_long)
    quarterly, dropped = validation.drop_empty_provinces(quarterly)
    # Use the production file's region for each province in both files.
    region_of = production.drop_duplicates("key").set_index("key").region
    quarterly["region"] = quarterly.key.map(region_of).fillna(quarterly.region)
    price_filled, price_log = validation.impute(quarterly)
    prod_filled, prod_log = validation.impute(production)
    errors, alternatives = validation.backtest(quarterly, price_filled)

    # 4. Integrate
    joined, unmatched = integration.integrate(prod_filled, price_filled)
    observed_join = joined.assign(price=joined.price.mask(joined.price_imputed.eq(True)),
                                  production=joined.production.mask(joined.prod_imputed.eq(True)))
    keys = set(price_filled.key)
    rates = pd.DataFrame({"observed_pct": integration.match_rate(observed_join, keys),
                          "after_imputation_pct": integration.match_rate(joined, keys)})

    # 5. Study the patterns, with and without imputed values
    growth_all, corr_all, flags_all, stability_all = [], [], [], []
    for label, include in (("with imputed", True), ("observed only", False)):
        panel = integration.annual(joined, include_imputed=include)
        growth = analysis.growth_table(panel)
        outliers = analysis.flag_outliers(analysis.yearly_changes(panel))
        pairs = analysis.outlier_pairs(outliers)
        corr_all.append(analysis.correlation_table(growth, label=label))
        corr_all.append(analysis.correlation_table(
            growth, pairs, f"{label}, without flagged outliers"))
        largest = panel.groupby("key").production.sum().idxmax()
        corr_all.append(analysis.correlation_table(
            growth, frozenset((largest, i) for i in growth.interval.unique()),
            f"{label}, without largest producer "
            f"({panel.loc[panel.key == largest, 'province'].iloc[0]})"))
        yearly, summary = analysis.regional_flags(panel)
        _, strict = analysis.regional_flags(panel, 0.75, 0.25)
        _, full = analysis.regional_flags(panel[panel.price_quarters == 4])
        full = full[["key", "years_compared", "years_flagged", "persistent"]]
        _, old = analysis.regional_flags(panel.assign(
            region=panel.key.map(config.PREVIOUS_REGION).fillna(panel.region)))
        old = old[["key", "years_flagged"]].rename(
            columns={"years_flagged": "years_flagged_old_regions"})
        growth_all.append(growth.assign(run=label))
        flags_all.append(yearly.assign(run=label))
        stability_all.append(summary.merge(
            strict[["key", "years_flagged", "persistent"]], on="key", how="left",
            suffixes=("", "_strict")).merge(
            full.add_suffix("_full_year").rename(columns={"key_full_year": "key"}),
            on="key", how="left").merge(old, on="key", how="left").assign(run=label))
        if include:
            main = (panel, growth, outliers, pairs, summary)
    panel, growth, outliers, pairs, summary = main
    models = analysis.pattern_check(analysis.yearly_changes(panel))
    observed_panel = integration.annual(joined, include_imputed=False)

    tables = {
        "clean_quarterly_joined": joined, "annual_panel": panel,
        "imputation_log_price": price_log, "imputation_log_production": prod_log,
        "imputation_backtest": errors, "imputation_alternative": alternatives,
        "match_rate_by_region": rates.reset_index(),
        "q1_price_change": pd.concat(growth_all), "q2_correlation": pd.concat(corr_all),
        "q3_yearly_flags": pd.concat(flags_all), "q3_summary": pd.concat(stability_all),
        "outliers": outliers[outliers.is_outlier], "pattern_check": models,
        "rtl_before_after_by_region": policy.region_summary(observed_panel),
        "rtl_before_after_by_province": policy.province_view(observed_panel),
        "rtl_benchmark_year_medians": policy.year_medians(observed_panel),
    }
    for name, table in tables.items():
        table.to_csv(out / f"{name}.csv", index=False, encoding="utf-8-sig")
    visualization.price_trends(joined, out / "price_trends.png")
    ends = panel[panel.year.isin([config.BENCHMARK_YEARS[0], config.BENCHMARK_YEARS[-1]])]
    estimated = set(ends.loc[ends.price_imputed | ends.prod_imputed, "key"])
    visualization.growth_scatter(growth, pairs, out / "growth_scatter.png", estimated)
    visualization.flag_ranking(summary, out / "flag_ranking.png")

    # Raw files must be byte-for-byte unchanged
    for path, digest in hashes.items():
        if acquisition.sha256(path) != digest:
            raise RuntimeError(f"Raw file changed during the run: {path}")

    def median_error(column):
        values = errors[column].dropna()
        return None if values.empty else round(float(values.median()), 2)

    historical, peer = median_error("abs_pct_error"), median_error("peer_abs_pct_error")
    warnings = []
    if historical is not None and historical > config.MAX_BACKTEST_ERROR:
        warnings.append(f"Historical-trend estimates miss observed prices by a median of "
                        f"{historical}%. Do not rely on 'with imputed' results; compare them "
                        f"with 'observed only'.")

    report = {
        "warnings": warnings,
        "production": prod_report, "price": price_report,
        "provinces_dropped_no_price": dropped, "unmatched_provinces": unmatched,
        "provinces_without_region": sorted(
            production.loc[production.region.isna(), "province"].unique()),
        "price_quarters_imputed": int(price_filled.is_imputed.sum()),
        "production_quarters_imputed": int(prod_filled.is_imputed.sum()),
        "price_quarters_still_missing": int(price_filled.value.isna().sum()),
        "backtest_median_abs_pct_error": {"historical_trend": historical, "peer_change": peer},
        "raw_sha256": hashes,
    }
    (out / "run_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report, tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production", default=ROOT / "data" / "production_all.csv")
    parser.add_argument("--price", default=ROOT / "data" / "prices_all.csv")
    parser.add_argument("--out", default=ROOT / "outputs")
    args = parser.parse_args()
    summary, _ = run(args.production, args.price, args.out)
    print(json.dumps(summary, indent=2, ensure_ascii=False))

