# F3 & F5 Findings: Price Coverage Gaps & 2019 RTL Before/After Comparison

## 1. Locations With No Price Data & Batanes Exclusion (F3)
- Auditing `data/prices_all.csv` across all regions shows that 7 places have **zero valid farmgate price records** in 2014–2025: Bacolod City, Batanes, Butuan City, Dinagat Islands, Puerto Princesa City, Sulu and Tawi-tawi.
- Batanes (Region II) is the clearest case: its production is reported, but it has no price in any of the 144 months. Estimating its prices from Cagayan Valley's regional median would invent a market series for an island province with no reported palay farmgate price.
- These places are therefore dropped from the price-dependent analysis (`validation.drop_empty_provinces` in `palay/validation.py`) but stay listed in the coverage audits (`outputs/run_report.json`, `outputs_profiling_all/`).

## 2. Before vs. After the Rice Tariffication Law (F5)
- **Policy date:** RA 11203 (Rice Tariffication Law) took effect on **5 March 2019**. `palay/visualization.py` marks this date with a dashed vertical line on every region in `outputs/price_trends.png`.
- **Method (`palay/policy.py`):** the comparison uses the benchmark years. "Before" = 2014 and 2017. "After" = 2020, 2023 and 2025. Only observed prices are used, not estimated ones.
- **Results:**
  - The nationwide median farmgate price was about PHP 18.62/kg before and PHP 17.88/kg after (-4.76%).
  - 56 of 70 provinces had a lower average price after.
  - Looking only at 2017 versus 2020, the median fell by about 7.83%.
- **Output files:**
  - `outputs/rtl_benchmark_year_medians.csv`
  - `outputs/rtl_before_after_by_region.csv`
  - `outputs/rtl_before_after_by_province.csv`
- **Caution:** prices are nominal (not adjusted for inflation), and this is a before/after description, not proof that the law caused the change.