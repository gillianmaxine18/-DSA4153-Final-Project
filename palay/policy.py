"""Before/after view of the 2019 Rice Tariffication Law (RA 11203, effective 5 March 2019).

Descriptive only: nominal prices, benchmark years only. A difference here is not
attributed to the law; other things changed over the same years.
"""
import pandas as pd

from . import config

PRE = [y for y in config.BENCHMARK_YEARS if y < 2019]      # 2014, 2017
POST = [y for y in config.BENCHMARK_YEARS if y > 2019]     # 2020, 2023, 2025


def province_view(panel):
    """One row per province: average price before and after, using observed prices only."""
    p = panel[panel.year.isin(config.BENCHMARK_YEARS) & panel.price.notna()]
    wide = p.pivot(index=["key", "province", "region"], columns="year", values="price")
    wide = wide.reindex(columns=config.BENCHMARK_YEARS)
    out = pd.DataFrame({
        "pre_2019_avg": wide[PRE].mean(axis=1),
        "post_2019_avg": wide[POST].mean(axis=1),
        "price_2017": wide[2017], "price_2020": wide[2020],
    }).dropna(subset=["pre_2019_avg", "post_2019_avg"]).reset_index()
    out["change_pct"] = (out.post_2019_avg / out.pre_2019_avg - 1) * 100
    out["change_2017_to_2020_pct"] = (out.price_2020 / out.price_2017 - 1) * 100
    return out


def region_summary(panel):
    """Median across provinces, per region and nationwide. Provinces counted with data."""
    prov = province_view(panel)
    rows = []
    for name, group in [("NATIONWIDE", prov), *prov.groupby("region")]:
        rows.append({
            "group": name, "provinces": len(group),
            "median_pre_2019_php_kg": group.pre_2019_avg.median(),
            "median_post_2019_php_kg": group.post_2019_avg.median(),
            "median_change_pct": group.change_pct.median(),
            "provinces_higher_after": int((group.change_pct > 0).sum()),
            "provinces_lower_after": int((group.change_pct < 0).sum()),
            "median_change_2017_to_2020_pct": group.change_2017_to_2020_pct.median(),
        })
    return pd.DataFrame(rows).round(2)


def year_medians(panel):
    p = panel[panel.year.isin(config.BENCHMARK_YEARS) & panel.price.notna()]
    out = p.groupby("year").price.agg(provinces="count", median_php_kg="median").round(2)
    return out.reset_index()

