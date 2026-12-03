
"""Missing-data rules: drop only when there is nothing, otherwise bootstrap and flag."""
import numpy as np
import pandas as pd

from . import config


def to_quarterly(price_long):
    """Average the monthly prices that exist and record how many months were used."""
    grouped = price_long.groupby(["key", "province", "region", "year", "quarter"], dropna=False)
    return grouped.value.agg(value="mean", n_months="count").reset_index()


def drop_empty_provinces(quarterly):
    """A province with no usable price in any period is removed from price analysis only."""
    counts = quarterly.groupby("key").value.count()
    empty = counts[counts == 0].index
    dropped = sorted(quarterly.loc[quarterly.key.isin(empty), "province"].unique())
    return quarterly[~quarterly.key.isin(empty)].copy(), dropped


def bootstrap_median(pool, rng, reps=config.BOOTSTRAP_REPS):
    """Resample changes with replacement. Returns median and 95% range of the mean change."""
    means = rng.choice(pool, size=(reps, len(pool)), replace=True).mean(axis=1)
    return np.median(means), np.percentile(means, 2.5), np.percentile(means, 97.5)


def history_pool(series, year, quarter):
    """Observed same-quarter year-on-year changes before the missing year."""
    pool = []
    for y in range(config.FIRST_YEAR + 1, year):
        now, before = series.get((y, quarter), np.nan), series.get((y - 1, quarter), np.nan)
        if np.isfinite(now) and np.isfinite(before) and before > 0:
            pool.append(now / before - 1)
    return np.array(pool)


def impute(table, seed=config.SEED):
    """Fill gaps from each province's own history.

    Only observed values are used as inputs, so one estimate never feeds another.
    Resampled changes are used to calculate the estimate; no rows are copied into the data.
    """
    rng = np.random.default_rng(seed)
    out = table.sort_values(["key", "year", "quarter"]).reset_index(drop=True)
    out["is_imputed"] = False
    out["low"] = out["high"] = np.nan
    log = []
    for key, group in out.groupby("key", sort=True):
        series = {(r.year, r.quarter): r.value for r in group.itertuples()}
        for row in group[group.value.isna()].itertuples():
            pool = history_pool(series, row.year, row.quarter)
            base = series.get((row.year - 1, row.quarter), np.nan)
            entry = {"province": row.province, "year": row.year, "quarter": row.quarter,
                     "history": len(pool)}
            if len(pool) < config.MIN_HISTORY or not (np.isfinite(base) and base > 0):
                reason = ("too little history" if len(pool) < config.MIN_HISTORY
                          else "previous year not observed")
                log.append({**entry, "status": f"left missing: {reason}"})
                continue
            mid, low, high = bootstrap_median(pool, rng)
            out.loc[row.Index, ["value", "low", "high"]] = base * (1 + np.array([mid, low, high]))
            out.loc[row.Index, "is_imputed"] = True
            log.append({**entry, "status": "imputed"})
    columns = ["province", "year", "quarter", "history", "status"]
    return out, pd.DataFrame(log, columns=columns)


def backtest(observed, imputed, seed=config.SEED):
    """Check the estimate against reality.

    For every imputed province-quarter, (a) hide the observed value of each peer in the
    same region and estimate it the same way, and (b) compute an alternative estimate
    from the peers' actual change in that year.
    """
    rng = np.random.default_rng(seed)
    series = {k: {(r.year, r.quarter): r.value for r in g.itertuples()}
              for k, g in observed.groupby("key")}
    errors, alternatives, checked = [], [], set()
    peer_errors, scored = [], set()      # each province-quarter is scored once
    for target in imputed[imputed.is_imputed].itertuples():
        y, q = target.year, target.quarter
        peers = observed[(observed.region == target.region) & (observed.year == y)
                         & (observed.quarter == q) & (observed.key != target.key)
                         & observed.value.notna()]
        changes = []
        for peer in peers.itertuples():
            base = series[peer.key].get((y - 1, q), np.nan)
            if not (np.isfinite(base) and base > 0 and peer.value > 0):
                continue
            changes.append(peer.value / base - 1)
            pool = history_pool(series[peer.key], y, q)
            if len(pool) >= config.MIN_HISTORY and (peer.province, y, q) not in scored:
                scored.add((peer.province, y, q))
                estimate = base * (1 + bootstrap_median(pool, rng)[0])
                errors.append({"region": target.region, "province": peer.province,
                               "year": y, "quarter": q, "actual": peer.value,
                               "estimate": estimate,
                               "abs_pct_error": abs(estimate / peer.value - 1) * 100})
        # Score the peer-change method the same way: hide one peer, use the other peers.
        known = {}
        for peer in peers.itertuples():
            base = series[peer.key].get((y - 1, q), np.nan)
            if np.isfinite(base) and base > 0 and peer.value > 0:
                known[peer.province] = (base, peer.value)
        for name, (base, actual) in known.items():
            others = [v / b - 1 for n, (b, v) in known.items() if n != name]
            if (name, y, q) not in checked and len(others) >= config.MIN_PROVINCES_FLAG:
                checked.add((name, y, q))
                estimate = base * (1 + bootstrap_median(others, rng)[0])
                peer_errors.append({"province": name, "year": y, "quarter": q,
                                    "peer_estimate": estimate,
                                    "peer_abs_pct_error": abs(estimate / actual - 1) * 100})
        if len(changes) >= config.MIN_PROVINCES_FLAG:
            base = series[target.key][(y - 1, q)]
            alternatives.append({"province": target.province, "year": y, "quarter": q,
                                 "historical_trend": target.value,
                                 "peer_change": base * (1 + bootstrap_median(changes, rng)[0]),
                                 "peers": len(changes)})
    errors = pd.DataFrame(errors, columns=["region", "province", "year", "quarter", "actual",
                                           "estimate", "abs_pct_error"]).drop_duplicates(
        ["province", "year", "quarter"])
    peer_errors = pd.DataFrame(peer_errors, columns=["province", "year", "quarter",
                               "peer_estimate", "peer_abs_pct_error"])
    errors = errors.merge(peer_errors, on=["province", "year", "quarter"], how="left")
    alternatives = pd.DataFrame(alternatives, columns=["province", "year", "quarter",
                                "historical_trend", "peer_change", "peers"])
    return errors, alternatives
