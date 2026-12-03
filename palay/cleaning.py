"""Standardize names, special characters, periods and duplicates, all by program."""
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

MISSING_TOKENS = {"", "..", "..."}
MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]
# footnote marks such as " a/", " 1/", ")d/" and "*"
FOOTNOTE = re.compile(r"(\s+[a-z]/|\s+\d+/|(?<=\))[a-z0-9]/|\*+)", re.IGNORECASE)
REGION_WORDS = re.compile(r"\b(region|car|ncr|barmm|armm|mimaropa)\b", re.IGNORECASE)
ALIAS_FILE = Path(__file__).with_name("aliases.csv")
BOUNDARY_FILE = Path(__file__).with_name("boundaries.csv")
PERIOD = ["year", "quarter", "month"]


def clean_name(label):
    text = unicodedata.normalize("NFKC", label)      # also turns non-breaking spaces into spaces
    text = text.strip().lstrip(".")                  # hierarchy dots
    text = FOOTNOTE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def match_key(name):
    """Comparison key: lower case, no accents or punctuation. Display names keep accents."""
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def load_aliases(path=ALIAS_FILE):
    table = pd.read_csv(path)
    return {match_key(v): s for v, s in zip(table.variant, table.standard)}


def detect_level(label):
    """PSA marks hierarchy with leading dots: none=national, 2=region, 4=province."""
    text = unicodedata.normalize("NFKC", label).strip()
    dots = len(text) - len(text.lstrip("."))
    name = clean_name(label)
    if match_key(name) == "philippines":
        return "national"
    if REGION_WORDS.search(name):
        return "region"
    if dots == 0 or dots >= 4:
        return "province"
    return "region"


def label_places(frame):
    """Add level, province and region. Region comes from the region row above each province."""
    aliases = load_aliases()
    out = frame.copy()
    region, levels, names, regions = None, [], [], []
    block_cols = [c for c in out.columns if c.lower() in ("commodity", "ecosystem/croptype")]
    previous_block = None
    for _, row in out.iterrows():
        block = tuple(row[c] for c in block_cols)
        if block != previous_block:                  # a new commodity block restarts the hierarchy
            region, previous_block = None, block
        level = detect_level(row["Geolocation"])
        name = clean_name(row["Geolocation"])
        name = aliases.get(match_key(name), name)
        if level == "region":
            region = name
        elif level == "national":
            region = None
        levels.append(level)
        names.append(name)
        regions.append(region)
    out["level"], out["province"], out["region"] = levels, names, regions
    out["key"] = out["province"].map(match_key)
    return out


def to_number(token, log):
    text = unicodedata.normalize("NFKC", str(token)).strip()
    if text in MISSING_TOKENS:
        return np.nan
    try:
        return float(text.replace(",", ""))
    except ValueError:
        log.append(text)                             # unknown symbol: reported, never guessed
        return np.nan


def parse_period(column):
    """'2014 Quarter 1' or '2014 January' -> (year, quarter, month). Others -> None."""
    match = re.fullmatch(r"(\d{4})\s+(.+)", column.strip())
    if not match:
        return None
    year, rest = int(match[1]), match[2].strip().casefold()
    quarter = re.fullmatch(r"quarter\s*([1-4])", rest)
    if quarter:
        return year, int(quarter[1]), 0
    if rest in MONTHS:
        month = MONTHS.index(rest) + 1
        return year, (month - 1) // 3 + 1, month
    return None                                      # semester and annual columns are excluded


def to_long(frame, report):
    periods = {c: parse_period(c) for c in frame.columns}
    periods = {c: p for c, p in periods.items()
               if p and config.FIRST_YEAR <= p[0] <= config.LAST_YEAR}
    if not periods:
        raise ValueError("No quarterly or monthly columns found for the study years")
    places = frame[frame.level == "province"]
    long = places.melt(id_vars=["key", "province", "region"], value_vars=list(periods),
                       var_name="period", value_name="raw")
    long[["year", "quarter", "month"]] = pd.DataFrame(
        [periods[p] for p in long.period], index=long.index)
    unknown = []
    long["value"] = [to_number(v, unknown) for v in long.raw]
    report["unknown_symbols"] = sorted(set(unknown))
    return long.drop(columns=["raw", "period"])


def mark_not_reported(long, report):
    """A long run of zeros means the place was not reported separately, not a zero harvest.

    Production only. Short runs of zeros (seasons with no harvest) are kept as zero.
    """
    ordered = long.sort_values(["key", "region", *PERIOD])
    row = ordered[["key", "region"]].astype(str).agg("|".join, axis=1)
    zero = ordered.value.eq(0)
    run = (zero.ne(zero.shift()) | row.ne(row.shift())).cumsum()
    length = zero.groupby(run).transform("size")
    marked = ordered.index[zero & (length >= config.ZERO_RUN_MISSING)]
    out = long.copy()
    out.loc[marked, "value"] = np.nan
    report["zero_quarters_treated_as_missing"] = (
        out.loc[marked].groupby("province").size().to_dict())
    return out


def combine_boundaries(long, kind, report, path=BOUNDARY_FILE):
    """Rebuild a divided province so that one boundary applies to all years.

    Production of the parts is added up. Prices cannot be added or fairly averaged, so
    only the row for the whole province is used.
    """
    table = pd.read_csv(path)
    report["combined_boundaries"] = {}
    for whole, group in table.groupby("whole"):
        part_keys = {match_key(p) for p in group.part}
        parts = long[long.key.isin(part_keys)]
        if parts.empty:
            continue
        key = match_key(whole)
        existing = long[long.key == key]
        if kind == "price":
            if parts.value.notna().any():
                raise ValueError(f"Parts of {whole} have prices; decide how to weight them")
            replacement = existing if len(existing) else parts.drop_duplicates(PERIOD)
        else:
            if existing.value.notna().any():
                raise ValueError(f"Both {whole} and its parts have production values")
            # A part counts from its first reported period; a later gap makes the total unknown.
            wide = parts.pivot(index=PERIOD, columns="key", values="value").sort_index()
            active = wide.notna().cummax()
            total = wide.sum(axis=1, min_count=1).mask((active & wide.isna()).any(axis=1))
            replacement = total.rename("value").reset_index()
            replacement["region"] = parts.region.iloc[0]
        replacement = replacement.assign(key=key, province=whole)
        long = pd.concat([long[~long.key.isin(part_keys | {key})], replacement],
                         ignore_index=True)
        report["combined_boundaries"][whole] = sorted(group.part)
    return long


def drop_duplicates(long, report):
    """Remove exact duplicates and merge rows of a province that PSA lists twice.

    When a province moved to another region, PSA keeps both rows and leaves one empty.
    Two different non-zero values for the same period still stop the run.
    """
    keys = ["key", *PERIOD]
    exact = long.duplicated(keys + ["value"])
    long = long[~exact].copy()
    report["exact_duplicates_removed"] = int(exact.sum())
    informative = long.value.notna() & long.value.ne(0)
    own_row = pd.Series(True, index=long.index)
    conflicts = long[informative][long[informative].duplicated(keys, keep=False)]
    if len(conflicts):
        raise ValueError("Same province and period with different values; check the source:\n"
                         + conflicts.head(20).to_string(index=False))
    if "region" in long.columns:
        # One region per province: the one on the row with the latest reported value.
        listed = long.groupby("key").region.nunique()
        moved = long[long.key.isin(listed[listed > 1].index)]
        report["listed_under_two_regions"] = {
            g.province.iloc[0]: sorted(g.region.dropna().unique())
            for _, g in moved.groupby("key")}
        latest = long[informative].sort_values(PERIOD).groupby("key").region.last()
        own_row = long.region.eq(long.key.map(latest))
        long["region"] = long.key.map(latest).fillna(long.region)
    # Keep the reported value; otherwise keep the row of the province's current region,
    # so a real zero there is not replaced by the empty row.
    rank = np.where(informative, 0, np.where(own_row, 1, 2))
    before = len(long)
    long = long.assign(_rank=rank).sort_values("_rank", kind="stable")
    long = long.drop_duplicates(keys).sort_index().drop(columns="_rank")
    report["empty_or_zero_repeats_removed"] = before - len(long)
    # Two provinces with identical full series are suspicious: flag them, do not delete them.
    wide = long.pivot(index="key", columns=PERIOD, values="value")
    wide = wide[wide.notna().sum(axis=1) >= 4]
    report["identical_series_to_review"] = sorted(wide.index[wide.duplicated(keep=False)])
    return long.reset_index(drop=True)


def clean(frame, kind):
    """kind is 'production' or 'price'. Returns (long table, report)."""
    column, wanted = (("Ecosystem/Croptype", config.CROPTYPE) if kind == "production"
                      else ("Commodity", config.PRICE_VARIETY))
    report = {"encoding": frame.attrs.get("encoding")}
    if column in frame.columns:
        values = frame[column].map(lambda v: clean_name(v).casefold())
        keep = values == wanted if kind == "production" else values.str.contains(wanted)
        if not keep.any():
            raise ValueError(f"No rows where {column} matches '{wanted}': {sorted(set(values))}")
        if frame.loc[keep, column].nunique() > 1:
            raise ValueError(f"More than one {column} matches '{wanted}'")
        frame = frame[keep]
    placed = label_places(frame)
    report["places_by_level"] = placed.level.value_counts().to_dict()
    long = to_long(placed, report)
    if kind == "production":
        long = mark_not_reported(long, report)
    long = combine_boundaries(long, kind, report)
    long = drop_duplicates(long, report)
    return long, report
