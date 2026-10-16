# Step 3: Scrapers, Ingestion & Ranking Engines

This directory contains the automated data extractors, pipeline builders, and acceptance test suites for **Stage 3 (Pre-Planting: Economic Viability Prioritization & Ranking Engine)**.

For an exploratory analysis of the extracted data and the live simulation engine, see the [Step 3 Exploratory Data Analysis Notebook](../step_3_exploratory_data_analysis.ipynb).

---

## Script Inventory

### 1. [`build_step3_datasets.ps1`](./build_step3_datasets.ps1)
* **Master Automation Pipeline & Acceptance Test Suite.**
* Compiles all 5 core economic datasets directly into [`../economic_data/`](../economic_data/):
  - `dcs_paddy_district_yields_timeseries.csv` (150 records)
  - `dcs_highland_crops_production.csv` (81 records)
  - `dcs_farmgate_producer_prices.csv` (20 commodities)
  - `crop_cultivation_cost_benchmarks.json` (20 cost structures)
  - `district_seasonal_crop_returns.json` (Full district-season returns matrix)
* Executes **5 Quality Acceptance Tests**:
  1. *DCS Paddy Completeness Check:* Verifies $\ge 150$ records across 25 districts.
  2. *Highland Crops Coverage Check:* Verifies presence of Big Onion, Potato, Maize, Chili, and Cassava.
  3. *Farmgate Price Completeness:* Verifies 20 complete pricing vectors with no missing values.
  4. *Ranking Engine Feasibility:* Verifies Big Onion & Maize profitability in Anuradhapura Yala.
  5. *Negative Margin Rejection:* Flags unviable crops (e.g. Potato in Anuradhapura) with `financial_hazard_flag = true`.
* **Execution:**
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\build_step3_datasets.ps1
  ```

### 2. [`scrape_dcs_paddy_yields.py`](./scrape_dcs_paddy_yields.py)
* Automated PDF table extractor for DCS seasonal paddy reports across 25 districts and 3 irrigation regimes (Major, Minor, Rainfed).

### 3. [`scrape_dcs_highland_crops.py`](./scrape_dcs_highland_crops.py)
* Web scraper for Department of Census and Statistics HTML highland crop production portals (Big Onion, Potato, Cassava, Maize, etc.).

### 4. [`extract_farmgate_prices.py`](./extract_farmgate_prices.py)
* Parser for DCS Statistical Abstract Chapter 8 (Table 8.15) producer prices and SEPC cost of cultivation studies per acre.

### 5. [`build_economic_ranking_engine.py`](./build_economic_ranking_engine.py)
* Multi-objective economic optimization script computing gross revenues, cultivation expenditures, net margins, Min-Max normalized economic scores ($S_{\text{econ}}$), and composite ranking indices ($R_c$).

### 6. [`build_eda_notebook.py`](./build_eda_notebook.py)
* Automated generator and execution harness for [`../step_3_exploratory_data_analysis.ipynb`](../step_3_exploratory_data_analysis.ipynb).
* Compiles all markdown explanations, formulas, code cells, executes them via `nbclient`, and pre-renders all high-resolution figures directly into the notebook.
