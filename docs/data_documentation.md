# Data Documentation & Schema Specification

## 1. Source Datasets (`data/`)
| File | Source | Granularity | Key Fields 
| :--- | :--- | :--- | :--- |
| `data/production_all.csv` | PSA OpenSTAT (Palay Volume of Production) | Region / Province × Year × Quarter | Geographic unit, Year (2014–2025), Quarter (Q1–Q4), Ecosystem/Type, Production (metric tonnes) |
| `data/prices_all.csv` | PSA OpenSTAT (Palay Farmgate Prices) | Region / Province × Year × Quarter | Geographic unit, Year (2014–2025), Quarter (Q1–Q4), Palay Variety (`Other Variety`), Price (PHP/kg) |

## 2. Geographic & Policy Reference Tables (`palay/`)
- **`palay/aliases.csv`:** Maps raw PSA spelling variants and historical province/region labels to canonical PSGC-aligned names across Regions I (Ilocos Region), II (Cagayan Valley), and III (Central Luzon).
- **`palay/boundaries.csv`:** Defines valid province-to-region hierarchy across the 16 target provinces and records the 2019 Rice Tariffication Law (RTL, RA 11203) structural break boundary.

## 3. Core Analytical Outputs (`outputs/`)
- **`clean_quarterly_joined.csv`:** Harmonised province-year-quarter panel joining cleaned production volume and quarterly averaged farmgate price.
- **`annual_panel.csv`:** Province-year aggregated panel used for annual growth rates and pre/post-2019 RTL comparisons.
- **`q1_price_change.csv`, `q2_correlation.csv`, `q3_yearly_flags.csv`, `q3_summary.csv`:** Diagnostic outputs answering Q1 (annualised price trajectories), Q2 (Spearman rank correlation between production and price growth), and Q3 (4-quadrant high-production / low-price divergence screening).
