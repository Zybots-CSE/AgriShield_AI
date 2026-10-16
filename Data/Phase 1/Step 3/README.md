# Phase 1 — Step 3: Economic Viability Prioritization Data

This folder contains all datasets, official source PDFs, benchmarks, and scraping/ranking modules for **Stage 3 (Pre-Planting: Economic Viability Prioritization)** of the AgriTech recommendation engine.

---

## Directory Structure

```
Data/Phase 1/Step 3/
├── step_3_exploratory_data_analysis.ipynb       # Interactive EDA Notebook with statistical & live ranking simulation
├── README.md                                    # This directory documentation
├── economic_data/                               # Harmonized datasets, cost models, and source PDFs
│   ├── dcs_paddy_district_yields_timeseries.csv # Historical 6-season paddy yields (kg/ha) across 25 districts
│   ├── dcs_highland_crops_production.csv        # Cash crops (onion, potato, chili, maize, legumes) by district
│   ├── dcs_farmgate_producer_prices.csv         # Farmgate commodity prices (LKR/kg) with trilingual names
│   ├── crop_cultivation_cost_benchmarks.json    # SEPC production cost breakdowns per acre (5 components)
│   ├── district_seasonal_crop_returns.json      # Precomputed net returns, economic scores & rankings
│   ├── README.md                                # Detailed dataset dictionary and schemas
│   └── raw_pdfs/                                # Official source reports from Department of Census & Statistics
│       ├── DCS_Abstract_Table_8.15_Producer_Prices.pdf
│       ├── DCS_Paddy_2024_2025Maha_Metric.pdf
│       ├── DCS_Paddy_2024Yala_Metric.pdf
│       ├── DCS_Paddy_2023_2024Maha_Metric.pdf
│       ├── DCS_Paddy_2023Yala_Metric.pdf
│       ├── DCS_Paddy_2022_2023Maha_Metric.pdf
│       └── DCS_Paddy_2022Yala_Metric.pdf
└── scrapers/                                    # Automated ingestion, builders, and acceptance tests
    ├── build_step3_datasets.ps1                 # Master compiler & automated acceptance test suite
    ├── scrape_dcs_paddy_yields.py               # DCS seasonal paddy statistics extractor
    ├── scrape_dcs_highland_crops.py             # Highland cash crops production extractor
    ├── extract_farmgate_prices.py               # Table 8.15 farmgate prices and SEPC cost benchmarks extractor
    ├── build_economic_ranking_engine.py         # Multi-objective economic ranking & hazard flagging engine
    └── README.md                                # Scraper documentation and execution commands
```

---

## Primary Deliverable: Interactive EDA Notebook

The full exploratory analysis, statistical evaluations, schema validations, and end-to-end integration simulation are consolidated in **[`step_3_exploratory_data_analysis.ipynb`](./step_3_exploratory_data_analysis.ipynb)**:
* **Dataset Inventory & Hygiene:** 100% data completeness checks, temporal validation (2022–2025), and 25-district coverage.
* **Visual & Statistical EDA:** 
  - Paddy productivity comparisons across Major Irrigation, Minor Irrigation, and Rainfed schemes.
  - Cash crop yield distributions (Big Onion, Potato, Maize, Chili, Cassava).
  - Farmgate commodity prices and Maha vs. Yala seasonal price spreads.
  - Price volatility index ($\sigma_p$) vs. gross return risk-matrix.
  - Production cost component breakdowns (Land Prep, Seeds, Fertilizer, Agro-chemicals, Labor).
* **Live Decision Support Simulation:** An interactive recommendation cell combining Stage 2 agronomic compatibility with Stage 3 economic optimization ($R_c$), dynamic $\alpha$ soil-stress penalty adjustment, and negative net margin hazard warning flags.

---

## Core Datasets Summary

### 1. `dcs_paddy_district_yields_timeseries.csv`
* **Source:** Department of Census and Statistics (DCS) Sri Lanka — Paddy Statistics Portal
* **Records:** 150 district-season entries (6 seasons $\times$ 25 administrative districts)
* **Columns:** `season`, `season_type`, `district`, `sown_extent_ha`, `harvested_extent_ha`, `yield_major_irrigation_kg_ha`, `yield_minor_irrigation_kg_ha`, `yield_rainfed_kg_ha`, `yield_total_kg_ha`, `production_mt`.

### 2. `dcs_highland_crops_production.csv`
* **Source:** DCS Highland & Cash Crops Portals
* **Target Commodities:** Big Onion, Potato, Maize, Chili, Cassava, Red Onion, Cowpea, Green Gram, Black Gram, Groundnut, Sweet Potato
* **Columns:** `crop_id`, `crop_name`, `district`, `season_or_year`, `cultivated_extent_ha`, `production_mt`, `average_yield_kg_ha`, `source`.

### 3. `dcs_farmgate_producer_prices.csv`
* **Source:** DCS Statistical Abstract (Chapter 8, Table 8.15) & SEPC Bulletins
* **Records:** 20 crop commodity baselines with complete pricing vectors
* **Columns:** `crop_id`, `crop_name_en`, `crop_name_si`, `crop_name_ta`, `unit`, `maha_avg_price_lkr`, `yala_avg_price_lkr`, `annual_avg_price_lkr`, `price_volatility_idx`.

### 4. `crop_cultivation_cost_benchmarks.json`
* **Source:** Department of Agriculture (DOA) Socio Economics and Planning Centre (SEPC)
* **Breakdown per acre:** Land preparation, Seed & nursery, Fertilizer & manure, Crop protection chemicals, Labor & harvesting.
* **Yield Benchmarks:** Stratified by dry zone irrigated, intermediate zone, and wet zone.

### 5. `district_seasonal_crop_returns.json`
* **Coverage:** All 25 districts across Maha and Yala seasons.
* **Parameters computed:** Expected yield ($\text{kg/acre}$), Farmgate price ($\text{LKR/kg}$), Gross revenue ($\text{LKR}$), Production cost ($\text{LKR}$), Net profit ($\text{LKR}$), Profit margin ($\%$), Normalized economic score ($S_{\text{econ}} \in [0, 1]$), Composite ranking index ($R_c$), and Financial hazard warning flags ($\Pi < 0$).
