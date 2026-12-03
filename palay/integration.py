"""Join price and production by province and quarter, then build the annual panel."""
import pandas as pd


def integrate(production, price):
    """Region labels come from the production file, so one mapping applies to all years."""
    left = production.rename(columns={"value": "production", "is_imputed": "prod_imputed"})
    right = price.rename(columns={"value": "price", "is_imputed": "price_imputed"})
    left = left[["key", "province", "region", "year", "quarter", "production", "prod_imputed"]]
    right = right[["key", "year", "quarter", "price", "price_imputed", "n_months"]]
    joined = left.merge(right, on=["key", "year", "quarter"], how="left", validate="one_to_one")
    unmatched = {"production_only": sorted(set(left.key) - set(right.key)),
                 "price_only": sorted(set(right.key) - set(left.key))}
    return joined, unmatched


def match_rate(joined, price_keys):
    """Share of province-quarters with both values, for provinces that have price data."""
    subset = joined[joined.key.isin(price_keys)]
    both = subset.production.notna() & subset.price.notna()
    return (both.groupby(subset.region).mean() * 100).round(1)


def annual(joined, include_imputed=True):
    data = joined.copy()
    if not include_imputed:
        data.loc[data.price_imputed.eq(True), "price"] = float("nan")
        data.loc[data.prod_imputed.eq(True), "production"] = float("nan")
    data["price_flag"] = data.price_imputed.eq(True) & data.price.notna()
    data["prod_flag"] = data.prod_imputed.eq(True) & data.production.notna()
    out = data.groupby(["key", "province", "region", "year"], dropna=False).agg(
        price=("price", "mean"), price_quarters=("price", "count"),
        production=("production", "sum"), prod_quarters=("production", "count"),
        price_imputed=("price_flag", "any"), prod_imputed=("prod_flag", "any")).reset_index()
    # A year with a missing production quarter is not a complete total.
    out.loc[out.prod_quarters < 4, "production"] = float("nan")
    return out
