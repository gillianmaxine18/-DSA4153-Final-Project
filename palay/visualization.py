"""Charts. The 2019 policy date is marked on the continuous 2014-2025 series."""
import re
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd

from . import config


def short_region(name):
    """'REGION III (CENTRAL LUZON)' -> 'Region III'; keeps the usual short names."""
    numbered = re.match(r"REGION ([IVX]+(?:-[A-Z])?)\b", name)
    if numbered:
        return f"Region {numbered[1]}"
    for short in ("CAR", "BARMM", "NCR", "MIMAROPA"):
        if re.search(rf"\b{short}\b", name):
            return short
    return name.title()


def price_trends(joined, path):
    data = joined.dropna(subset=["price"]).copy()
    data["date"] = pd.to_datetime(dict(year=data.year, month=data.quarter * 3 - 1, day=15))
    calendar = pd.to_datetime([f"{y}-{3 * q - 1:02d}-15"
                               for y in range(config.FIRST_YEAR, config.LAST_YEAR + 1)
                               for q in range(1, 5)])
    regions = sorted(data.region.dropna().unique())
    cols = 3
    rows = -(-len(regions) // cols)
    fig, axes = plt.subplots(rows, cols, figsize=(14, 3 * rows + 1), sharex=True, sharey=True,
                             squeeze=False)
    for ax, region in zip(axes.flat, regions):
        sub = data[data.region == region]
        # One column per province on a full quarterly calendar, so gaps stay visible.
        wide = sub.pivot(index="date", columns="key", values="price").reindex(calendar)
        for key in wide:
            ax.plot(wide.index, wide[key], color="#B9D3A0", linewidth=1, marker=".",
                    markersize=2)
        ax.plot(wide.median(axis=1), color="#4E7A3A", linewidth=2, label="regional median")
        marked = sub[sub.price_imputed.eq(True)]
        ax.scatter(marked.date, marked.price, marker="x", color="#D6455D", label="imputed",
                   zorder=3)
        ax.axvline(pd.Timestamp(config.RTL_EFFECTIVE), color="black", linestyle="--",
                   linewidth=1, label="RA 11203 takes effect")
        ax.set_title(textwrap.fill(region, 36), fontsize=10)
        ax.set_ylabel("PHP per kg")
    for ax in list(axes.flat)[len(regions):]:
        ax.axis("off")
    handles = {}
    for ax in axes.flat:
        handles.update(dict(zip(*ax.get_legend_handles_labels()[::-1])))
    fig.legend(handles.values(), handles.keys(), loc="lower center", ncol=3)
    fig.suptitle("Quarterly palay farmgate price by region (nominal)")
    height = 3 * rows + 1
    fig.tight_layout(rect=(0, 0.5 / height, 1, 1 - 0.2 / height))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def growth_scatter(growth, outliers, path, estimated=frozenset()):
    interval = f"{config.BENCHMARK_YEARS[0]}-{config.BENCHMARK_YEARS[-1]}"
    data = growth[growth.interval == interval].dropna(
        subset=["price_growth", "production_growth"])
    fig, ax = plt.subplots(figsize=(8, 6))
    flagged = data.key.map(lambda k: (k, interval) in outliers)
    ax.scatter(data[~flagged].production_growth * 100, data[~flagged].price_growth * 100,
               color="#B9D3A0", edgecolors="#4E7A3A", label="province")
    ax.scatter(data[flagged].production_growth * 100, data[flagged].price_growth * 100,
               marker="D", color="#F4A6B7", edgecolors="#B03A52",
               label="has a flagged outlier year (kept)")
    marked = data[data.key.isin(estimated)]
    if len(marked):
        ax.scatter(marked.production_growth * 100, marked.price_growth * 100, s=140,
                   facecolors="none", edgecolors="#D6455D", label="uses an estimated value")
        for row in marked.itertuples():
            ax.annotate(row.province, (row.production_growth * 100, row.price_growth * 100),
                        textcoords="offset points", xytext=(8, 4), fontsize=8)
    ax.set_xlabel("Annualized production growth (%)")
    ax.set_ylabel("Annualized price growth (%)")
    ax.set_title(f"Production growth and price growth, {interval} (n={len(data)})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def flag_ranking(summary, path):
    data = summary[summary.years_flagged > 0].head(25).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, max(3, 0.32 * len(data) + 1.5)))
    labels = data.province + " (" + data.region.map(short_region) + ")"
    persistent = data.years_flagged >= config.PERSISTENT_YEARS
    ax.barh(labels, data.years_flagged, edgecolor="#4E7A3A",
            color=persistent.map({True: "#F4A6B7", False: "#B9D3A0"}))
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.axvline(config.PERSISTENT_YEARS - 0.5, color="black", linestyle="--", linewidth=1)
    ax.set_xlabel("Benchmark years flagged\n(high production, price below regional median)")
    ax.set_title("Provinces flagged most often (top 25)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)