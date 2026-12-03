"""SYNTHETIC test files that imitate the PSA layout. Random numbers - never report them."""
from pathlib import Path

import numpy as np

REGIONS = {
    "..CORDILLERA ADMINISTRATIVE REGION (CAR)": ["Abra", "Apayao", "Benguet"],
    "..REGION II (CAGAYAN VALLEY)": ["Batanes", "Cagayan", "Isabela", "Nueva Vizcaya", "Quirino"],
    "..REGION III (CENTRAL LUZON)": ["Aurora", "Bataan", "Bulacan", "Nueva Ecija", "Pampanga",
                                     "Tarlac", "Zambales"],
}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
YEARS = range(2014, 2026)


def write(folder):
    folder = Path(folder)
    rng = np.random.default_rng(0)
    quarters = [f"{y} Quarter {q}" for y in YEARS for q in range(1, 5)] + ["2025 Annual"]
    months = [f"{y} {m}" for y in YEARS for m in MONTHS]
    prod = ['"Synthetic production table"', "",
            ";".join(f'"{c}"' for c in ["Ecosystem/Croptype", "Geolocation", *quarters])]
    price = ['"Synthetic price table by Geolocation"', "",
             ";".join(f'"{c}"' for c in ["Geolocation", "Commodity", *months])]
    for region, provinces in REGIONS.items():
        for label in [region] + [f"....{p}" for p in provinces]:
            name = label.lstrip(".")
            level = rng.uniform(1_000, 200_000)
            values = [f"{level * rng.uniform(0.7, 1.3):.2f}" for _ in quarters]
            prod.append(";".join(['"Palay"', f'"{label}"', *values]))
            base = rng.uniform(14, 18)
            for commodity in ("Palay [Paddy] Fancy, dry", "Palay [Paddy] Other Variety, dry"):
                cells = []
                for i in range(len(months)):
                    year = 2014 + i // 12
                    value = f"{base * (1 + 0.02 * (year - 2014)) * rng.uniform(0.9, 1.1):.2f}"
                    if "Fancy" in commodity or name == "Batanes":
                        value = ".."
                    if name == "Bulacan" and year == 2025:
                        value = ".."
                    cells.append(value)
                # footnote mark and non-breaking space on purpose
                shown = label + (" a/" if name == "Quirino" else "")
                shown = shown.replace("Nueva Ecija", "Nueva  Ecija")
                price.append(";".join([f'"{shown}"', f'"{commodity}"', *cells]))
    price.append(price[-1])                                   # exact duplicate on purpose
    (folder / "synthetic_production.csv").write_text("\n".join(prod), encoding="utf-8-sig")
    (folder / "synthetic_price.csv").write_text("\n".join(price), encoding="utf-8-sig")
    return folder / "synthetic_production.csv", folder / "synthetic_price.csv"
