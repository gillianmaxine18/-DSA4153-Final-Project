"""Q1 price change, Q2 correlation, Q3 regional benchmark, outliers and pattern check."""
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.tree import DecisionTreeRegressor

from . import config

YEARS = config.BENCHMARK_YEARS
INTERVALS = list(zip(YEARS[:-1], YEARS[1:])) + [(YEARS[0], YEARS[-1])]


def annualized(end, start, years):
    ratio = (end / start).where((end > 0) & (start > 0))
    return ratio ** (1 / years) - 1


def growth_table(panel):
    """Q1: annualized growth per province and interval, ranked within region and nationwide."""
    wide = panel.set_index(["key", "province", "region", "year"])[["price", "production"]]
    wide = wide.unstack("year")
    parts = []
    for start, end in INTERVALS:
        if ("price", start) not in wide or ("price", end) not in wide:
            continue
        part = pd.DataFrame({
            "price_growth": annualized(wide[("price", end)], wide[("price", start)], end - start),
            "production_growth": annualized(wide[("production", end)],
                                            wide[("production", start)], end - start),
        }).reset_index()
        part["interval"] = f"{start}-{end}"
        parts.append(part)
    out = pd.concat(parts, ignore_index=True)
    out["rank_national"] = out.groupby("interval").price_growth.rank(ascending=False, method="min")
    out["rank_in_region"] = out.groupby(["interval", "region"]).price_growth.rank(
        ascending=False, method="min")
    return out


def correlate(data):
    result = {"n": len(data), "spearman": np.nan, "spearman_p": np.nan,
              "pearson": np.nan, "pearson_p": np.nan}
    if (len(data) >= config.MIN_PROVINCES_CORR and data.production_growth.nunique() > 1
            and data.price_growth.nunique() > 1):
        s = stats.spearmanr(data.production_growth, data.price_growth)
        p = stats.pearsonr(data.production_growth, data.price_growth)
        result.update(spearman=s.statistic, spearman_p=s.pvalue,
                      pearson=p.statistic, pearson_p=p.pvalue)
    return result


def correlation_table(growth, excluded=frozenset(), label="all"):
    """Q2: overall and within-region correlation for each interval.

    `excluded` holds (province key, interval) pairs left out for sensitivity runs.
    """
    pairs = pd.Series(list(zip(growth.key, growth.interval)), index=growth.index)
    data = growth[~pairs.isin(excluded)].dropna(subset=["price_growth", "production_growth"])
    rows = []
    for interval, group in data.groupby("interval"):
        rows.append({"run": label, "interval": interval, "group": "ALL", **correlate(group)})
        for region, sub in group.groupby("region"):
            rows.append({"run": label, "interval": interval, "group": region, **correlate(sub)})
    return pd.DataFrame(rows)


def regional_flags(panel, prod_quantile=0.5, price_quantile=0.5):
    """Q3: high production and price below the same-year regional benchmark."""
    rows = []
    data = panel[panel.year.isin(YEARS)].dropna(subset=["price", "production"])
    for (year, region), group in data.groupby(["year", "region"]):
        if len(group) < config.MIN_PROVINCES_FLAG:
            continue                                 # too small to compare
        prod_cut = group.production.quantile(prod_quantile)
        price_cut = group.price.quantile(price_quantile)
        part = group[["key", "province", "region", "year", "price", "production",
                      "price_imputed", "prod_imputed"]].copy()
        part["price_gap"] = group.price - price_cut
        part["flag"] = (group.production >= prod_cut) & (group.price < price_cut)
        rows.append(part)
    yearly = pd.concat(rows, ignore_index=True)
    summary = yearly.groupby(["key", "province", "region"]).agg(
        years_compared=("year", "count"), years_flagged=("flag", "sum")).reset_index()
    summary["persistent"] = summary.years_flagged >= config.PERSISTENT_YEARS
    summary = summary.sort_values(["years_flagged", "province"], ascending=[False, True])
    return yearly, summary


def yearly_changes(panel):
    data = panel.sort_values(["key", "year"]).copy()
    prev = data.groupby("key")[["year", "price", "production", "price_imputed",
                                "prod_imputed"]].shift()
    consecutive = prev.year == data.year - 1
    for name, source in (("price_change", "price"), ("production_change", "production")):
        ratio = data[source] / prev[source].where(prev[source] > 0)
        data[name] = (ratio - 1).where(consecutive)
    data["uses_imputed"] = (data.price_imputed | data.prod_imputed
                            | prev.price_imputed.eq(True) | prev.prod_imputed.eq(True))
    return data


def flag_outliers(changes):
    """Flag unusual year-on-year price changes within each year. They are kept in the data."""
    data = changes.dropna(subset=["price_change"]).copy()
    median = data.groupby("year").price_change.transform("median")
    mad = (data.price_change - median).abs().groupby(data.year).transform("median")
    data["modified_z"] = 0.6745 * (data.price_change - median) / mad.where(mad > 0)
    data["is_outlier"] = data.modified_z.abs() > config.OUTLIER_Z
    return data


def outlier_pairs(outliers):
    """(province, interval) pairs where a flagged change falls inside the interval."""
    pairs = set()
    for row in outliers[outliers.is_outlier].itertuples():
        for start, end in INTERVALS:
            if start < row.year <= end:
                pairs.add((row.key, f"{start}-{end}"))
    return frozenset(pairs)


def pattern_check(changes):
    """Does a model learn a pattern that holds on later years, or does it only memorize?"""
    data = changes[~changes.uses_imputed].dropna(subset=["price_change", "production_change"])
    data = data.sort_values(["key", "year"]).copy()
    previous = data.groupby("key")[["year", "price_change"]].shift()
    data["last_change"] = previous.price_change.where(previous.year == data.year - 1)
    data = data.dropna(subset=["last_change"])       # same rows for every model and baseline
    features = pd.get_dummies(data[["production_change", "region"]], columns=["region"],
                              dtype=float)
    train, test = data.year.isin(config.TRAIN_YEARS), data.year.isin(config.TEST_YEARS)
    if train.sum() < 10 or test.sum() < 5:
        return pd.DataFrame(columns=["model", "train_mae", "test_mae", "n_train", "n_test"])
    target = data.price_change
    predictions = {
        "baseline: same change as last year": data.last_change,
        "baseline: average training change": pd.Series(target[train].mean(), index=data.index),
    }
    for name, model in {
        "ridge regression": Ridge(alpha=1.0),
        "shallow tree (depth 3)": DecisionTreeRegressor(max_depth=3, min_samples_leaf=10,
                                                        random_state=config.SEED),
        "unlimited tree (memorization check)": DecisionTreeRegressor(random_state=config.SEED),
    }.items():
        model.fit(features[train], target[train])
        predictions[name] = pd.Series(model.predict(features), index=data.index)
    return pd.DataFrame([{
        "model": name,
        "train_mae": mean_absolute_error(target[train], p[train]),
        "test_mae": mean_absolute_error(target[test], p[test]),
        "n_train": int(train.sum()), "n_test": int(test.sum()),
    } for name, p in predictions.items()])
