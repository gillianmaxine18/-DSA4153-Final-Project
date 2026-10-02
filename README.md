# Diagnostic Analysis of Palay Production Volume and Farmgate Price Divergence in Northern and Central Luzon (2014–2025)
An empirical data pipeline that ingests, cleans, validates, and merges official Philippine Statistics Authority (PSA) farmgate price and production volume datasets across 3-year triennial intervals (2014, 2017, 2020, 2023, 2025). This tool generates province-level rankings, 4-quadrant diagnostic scatter plots, and regional price-trajectory evaluations to help agricultural authorities prioritize local field interventions.

**Executive Summary**
  - **Target Audience:** Department of Agriculture Regional Field Offices (DA-RFO I, II, III) and Provincial Agriculture Offices (PAOs across 16 provinces).
  - **Geographic Scope:** 16 Provinces in Northern and Central Luzon (Region I: Ilocos, Region II: Cagayan Valley, Region III: Central Luzon).
  - **Temporal Granularity:** 2014–2025 sampled at 3-year triennial benchmark intervals (2014, 2017, 2020, 2023, 2025), evaluated quarterly (Q1–Q4).
  - **Primary Commodity:** Palay (Dry / Fresh Cereal Farmgate Prices in PHP/kg and Production Volume in Metric Tons).

**Problem Statement:**
- Rice farmers' net incomes depend on both their harvest yield and the farmgate price they secure per kilogram. However, changes in production volume and local farmgate prices do not always move together, resulting in severe price drops during harvest surges in specific provinces. While agricultural policy discussions often evaluate rice prices at the national level, post-harvest support and buying station allocations occur province by province.
This project delivers a **diagnostic screening workflow** that flags which provinces in **Northern and Central Luzon** combine high or growing palay production output with persistently weak farmgate prices, tracking these spatial patterns across 10+ years of official PSA data.

**Core Analytical Questions**
1. **Triennial Longitudinal Price Shift:** How have provincial palay farmgate prices evolved across 3-year benchmark periods (2014, 2017, 2020, 2023, 2025) across Regions I, II, and III?
2. **Price-Volume Growth Association:** Across triennial intervals, do provinces with higher production volume growth systematically exhibit weaker farmgate price growth? (Evaluated as a statistical association, not causation).
3. **Outlier Tracking & Stability:** Which specific provinces consistently operate as negative diagnostic outliers (high production volume paired with persistently low farmgate prices), and how stable is this ranking across 3-year intervals?
