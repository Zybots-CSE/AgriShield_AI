# Step 3: Economic Data Repository

This directory contains the cleaned, harmonized economic datasets and official source documentation for **Stage 3 (Pre-Planting: Economic Viability Prioritization & Ranking Engine)** of the AgriTech Smart Soil Telemetry & Decision Support System.

For an interactive exploratory analysis, visualizations, and live ranking simulations, see the [Step 3 Exploratory Data Analysis Notebook](../step_3_exploratory_data_analysis.ipynb).

---

## Dataset Catalog

### 1. [`dcs_paddy_district_yields_timeseries.csv`](./dcs_paddy_district_yields_timeseries.csv)
* **Source:** Department of Census and Statistics (DCS) Sri Lanka — Paddy Statistics Portal
* **Records:** 150 seasonal district entries (6 seasons $\times$ 25 administrative districts)
* **Temporal Span:** 2022 Yala to 2024/25 Maha (3-year rolling average window)
* **Key Columns:**
  - `season`: Cultivation season label (e.g., `2024-2025 Maha`, `2024 Yala`)
  - `season_type`: Macro season (`Maha` or `Yala`)
  - `district`: Sri Lanka Administrative District (25 districts)
  - `sown_extent_ha` & `harvested_extent_ha`: Land area under cultivation
  - `yield_major_irrigation_kg_ha`: Paddy productivity under major reservoir schemes
  - `yield_minor_irrigation_kg_ha`: Paddy productivity under minor village tanks
  - `yield_rainfed_kg_ha`: Productivity under rainfed conditions
  - `yield_total_kg_ha`: District-wide weighted average paddy productivity
  - `production_mt`: Total district paddy harvest in metric tons

### 2. [`dcs_highland_crops_production.csv`](./dcs_highland_crops_production.csv)
* **Source:** DCS Highland & Cash Crops Portals
* **Records:** 81 district-crop entries covering major agricultural production hubs
* **Target Commodities (11 Crops):**
  - Big Onion, Potato, Maize, Green Chili, Red Onion, Cassava (Manioc), Sweet Potato, Cowpea, Green Gram, Black Gram, Groundnut
* **Key Columns:**
  - `crop_id`, `crop_name`, `district`, `year`, `season`
  - `extent_ha`: Cultivated area
  - `production_mt`: Net production
  - `yield_kg_ha`: Extracted productivity ($\text{kg/ha}$)
  - `yield_kg_acre`: Normalized productivity per acre ($\text{kg/acre} = \frac{\text{yield\_kg\_ha}}{2.471}$)

### 3. [`dcs_farmgate_producer_prices.csv`](./dcs_farmgate_producer_prices.csv)
* **Source:** DCS Statistical Abstract Chapter 8 (Table 8.15: Producer Prices in Agricultural Produce) & Socio Economics and Planning Centre (SEPC)
* **Records:** 20 agricultural commodities with trilingual metadata and complete price vectors
* **Key Columns:**
  - `crop_id`: Standardized alphanumeric crop identifier
  - `crop_name_en`, `crop_name_si`, `crop_name_ta`: English, Sinhala, and Tamil commodity names
  - `unit`: Pricing unit (Standardized to `kg`)
  - `maha_avg_price_lkr`: Average farmgate price during Maha harvest season ($\text{LKR/kg}$)
  - `yala_avg_price_lkr`: Average farmgate price during Yala harvest season ($\text{LKR/kg}$)
  - `annual_avg_price_lkr`: Baseline 12-month annual average price
  - `price_volatility_idx`: Historical price fluctuation coefficient ($\sigma_p \in [0.08, 0.38]$)

### 4. [`crop_cultivation_cost_benchmarks.json`](./crop_cultivation_cost_benchmarks.json)
* **Source:** Department of Agriculture (DOA) SEPC Cost of Cultivation Studies
* **Records:** 20 crop production cost models
* **Sub-components per Acre:**
  1. `land_preparation`: Tractor hire, plowing, harrowing, bund plastering
  2. `seed_and_nursery`: Certified seed paddy, nursery preparation, seedling costs
  3. `fertilizer_and_manure`: Basal and top-dressing mineral/organic fertilizers
  4. `crop_protection_chemicals`: Weedicides, pesticides, fungicides
  5. `hired_labor_and_harvesting`: Planting, weeding, harvesting, threshing
  6. `total_production_cost_per_acre`: Consolidated cultivation expenditure per acre ($\text{LKR}$)
* **Zone Yield Benchmarks:** Stratified by `dry_zone_irrigated`, `intermediate_zone`, and `wet_zone`.

### 5. [`district_seasonal_crop_returns.json`](./district_seasonal_crop_returns.json)
* **Scope:** Precomputed multi-objective economic profitability matrix across districts and seasons
* **Attributes per Candidate:**
  - `expected_yield_kg_acre`, `farmgate_price_lkr_kg`, `expected_gross_revenue_lkr`
  - `production_cost_per_acre_lkr`, `expected_net_profit_per_acre_lkr`, `profit_margin_pct`
  - `economic_score_s_econ` ($\in [0, 1]$), `composite_ranking_index` ($R_c$)
  - `financial_hazard_flag`: Active warning (`true`) when expected net profit is negative ($\Pi < 0$).

### 6. [`raw_pdfs/`](./raw_pdfs/)
* Official DCS statistical publications used as primary source ground truth:
  - `DCS_Abstract_Table_8.15_Producer_Prices.pdf`
  - `DCS_Paddy_2024_2025Maha_Metric.pdf`
  - `DCS_Paddy_2024Yala_Metric.pdf`
  - `DCS_Paddy_2023_2024Maha_Metric.pdf`
  - `DCS_Paddy_2023Yala_Metric.pdf`
  - `DCS_Paddy_2022_2023Maha_Metric.pdf`
  - `DCS_Paddy_2022Yala_Metric.pdf`
