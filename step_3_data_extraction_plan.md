# Pre-Planting Pipeline (Stage 3): Data Extraction & Ingestion Blueprint
## Economic Viability Prioritization, Historical Yields & Farmgate Price Forecasting

---

## 1. Executive Overview & Scope

According to the system architecture outlined in [`1. agritech_hackathon_system_architecture.md`](./1.%20agritech_hackathon_system_architecture.md), **Track 1 Stage 3** implements the **Economic Viability Prioritization Module**.

While Stage 1 enforces physiological viability and Stage 2 computes agronomic suitability percentages from soil telemetry, **Stage 3 guarantees that the farmer receives economically rational, profit-maximizing recommendations**. A crop that is biologically viable in a given soil can still be economically disastrous if:
* Local district yields for that crop are historically depressed.
* Seasonal harvest gluts in Maha or Yala trigger severe farmgate price drops.
* Production and labor costs outweigh expected gross revenues.

To eliminate unfeasible suggestions and rank the top 3–5 recommendations, Stage 3 requires five core economic datasets:
1. **DCS Paddy District Yield Time Series:** Historical seasonal time series (Maha and Yala from 1951 to present) tracking sown extent, harvested extent, net production, and average yields ($\text{kg/ha}$) broken down across all 25 districts and hydrological schemes (Major irrigation, Minor irrigation, Rainfed).
2. **DCS Highland & Cash Crop Statistics:** District-level cultivated extent and seasonal production figures for critical cash crops: **Big Onion, Maize, Potato, Cassava, Chili, and Grain Legumes**.
3. **DCS Agricultural Prices (Chapter 8, Table 8.15):** Official producer price indices and farmgate commodity prices ($\text{LKR/kg}$) collected across Sri Lankan rural markets.
4. **DOA / SEPC Monthly Crop Forecasts & Open Data Archives:** Seasonal commodity forecast bulletins and production archives published by the Socio Economics and Planning Centre (SEPC) and the Sri Lanka Open Data Portal (`data.gov.lk`).
5. **DCS Cost of Production Benchmarks:** Official district-level production expenditure benchmarks (labor, machinery, seed, and fertilizer) per acre.

This document details the reverse-engineered architecture, extraction scripts, schema definitions, and mathematical formulation for the Stage 3 Economic Ranking Engine.

---

## 2. Source Inventory & Reverse-Engineered Architecture

```
┌───────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   STAGE 3 ECONOMIC SOURCES                                    │
└───────┬───────────────────────────────┬───────────────────────────────┬───────────────────────┘
        │                               │                               │
        ▼                               ▼                               ▼
[ DCS Paddy Statistics ]     [ DCS Highland Crops ]          [ Prices & Open Gov Archives ]
• Seasonal Time Series       • Production & Extent           • DCS Abstract Chap 8 (Table 8.15)
• 25 Districts (Maha/Yala)   • Big Onion, Potato, Chili      • Farmgate Prices (LKR/kg)
• Major/Minor/Rainfed Yields • Maize, Cassava, Sugarcane     • SEPC Monthly Crop Forecasts
• Metric PDF Repositories    • Direct HTML Time Tables       • data.gov.lk CKAN Open Data
        │                               │                               │
        └───────────────────────┬───────┴───────────────────────────────┘
                                │
                                ▼
        ┌───────────────────────────────────────────────┐
        │       AUTOMATED INGESTION & HARMONIZATION     │
        └───────────────────────┬───────────────────────┘
                                │
        ┌───────────────────────┴───────────────────────┐
        ▼                                               ▼
[ District Yield Baselines ]                   [ Farmgate Price & Cost DB ]
• dcs_paddy_district_yields.csv                • dcs_farmgate_producer_prices.csv
• dcs_highland_crops_production.csv            • crop_cultivation_cost_benchmarks.json
• 3-year rolling average yields per acre       • seasonal_economic_returns_summary.json
```

---

### 2.1 DCS Paddy Statistics Portal
* **Master URL:** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/PaddyStatistics`
* **Underlying Architecture:**
  * The portal hosts seasonal records from 1951 to the most recent releases (**2025 Yala, 2024/25 Maha, 2024 Yala, 2023/24 Maha**, etc.).
  * Each season links to an embedded metric unit report:
    `https://www.statistics.gov.lk/Agriculture/StaticalInformation/PaddyStatistics/MetricUnits/IncludingMahaweli/<SEASON>`
  * Under the hood, every seasonal table is served as a direct PDF document under a uniform URI template:
    ```
    https://www.statistics.gov.lk/Resource/en/Agriculture/paddystatistics/PaddyStatsPages/<SEASON>_Metric.pdf
    ```
    Examples:
    * `https://www.statistics.gov.lk/Resource/en/Agriculture/paddystatistics/PaddyStatsPages/2024_2025Maha_Metric.pdf`
    * `https://www.statistics.gov.lk/Resource/en/Agriculture/paddystatistics/PaddyStatsPages/2024Yala_Metric.pdf`
    * `https://www.statistics.gov.lk/Resource/en/Agriculture/paddystatistics/PaddyStatsPages/2023_2024Maha_Metric.pdf`
* **Attributes per District Record:**
  * District / Special Area (e.g., Anuradhapura, Polonnaruwa, Kurunegala, Mahaweli 'H', 'B', 'C', 'G')
  * Gross Extent Sown & Net Extent Harvested ($\text{ha}$)
  * Average Yield ($\text{kg/ha}$) categorized by:
    * Major Irrigation Schemes
    * Minor Irrigation Schemes
    * Rainfed Conditions
    * Total All-Island Average
  * Total Production ($\text{MT}$ / Metric Tons)

---

### 2.2 DCS Highland Crops Statistics Portal
* **Master URL:** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/HighlandCrops`
* **Underlying Architecture:**
  * Serves structured HTML tables for seasonal cash crops across all 25 districts spanning multi-decade time series (2000 to present):
    * **Big Onion:** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/BigOnion`
    * **Potato:** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/Potato`
    * **Cassava:** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/cassava`
    * **Seasonal Crops (Chili, Maize, Legumes):** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/SeasonalCrops`
    * **Sugarcane:** `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/sugarcanenationaltotal`
* **Extracted Attributes:**
  * District name
  * Sown area / Extent ($\text{ha}$)
  * Annual and seasonal production ($\text{MT}$)
  * Derived average productivity index ($\text{kg/ha} = \frac{\text{Production MT} \times 1000}{\text{Extent ha}}$)

---

### 2.3 DCS Statistical Abstract: Agricultural Prices (Chapter 8, Table 8.15)
* **Resource URL:** `https://www.statistics.gov.lk/abstract2024/CHAP8/8.15.pdf`
* **Content:** Official producer prices (farmgate prices in $\text{LKR per kg}$) across major crop commodities:
  * Grains: Paddy (Samba, Nadu), Maize, Kurakkan (Finger millet)
  * Pulses: Green gram, Cowpea, Black gram, Soya bean
  * Oil crops: Gingelly, Groundnut
  * Vegetables & Condiments: Dried chili, Green chili, Red onion, Big onion, Tomato, Brinjal, Cabbage, Carrot, Beans, Beetroot, Pumpkin
  * Tubers: Potato, Sweet potato, Manioc (Cassava)
* **Role in Pipeline:** Defines the baseline commodity farmgate price vector ($\hat{P}_{crop}$ in $\text{LKR/kg}$) used to convert physical yield into expected gross revenue.

---

### 2.4 Sri Lanka Open Government Data Portal (`data.gov.lk`) & SEPC Bulletins
* **Target Datasets:**
  * Paddy Statistics: `https://data.gov.lk/dataset/paddy-production-statistics-yala-2010`
  * Cereal Archives: `https://data.gov.lk/dataset/cereal-production-statistics-maha-season-2011`
  * Monthly Crop Forecast Bulletins: `https://data.gov.lk/dataset/crop-forecast`
* **Underlying Platform:** Comprehensive Knowledge Archive Network (CKAN).
* **Technical Note on TLS:**
  * `data.gov.lk` frequently exhibits SSL certificate expiration errors on public HTTP agents.
  * Ingestion scripts must enforce SSL unverified fallback context (`ssl._create_unverified_context()` in Python or `curl -k`).
  * Direct API queries via the CKAN package API:
    `https://data.gov.lk/api/3/action/package_show?id=<DATASET_ID>` allow automated resource file link discovery.

---

## 3. Target File Schema & Directory Structure

All extracted economic datasets, scripts, and precomputed return matrices reside in `Data/Phase 1/Step 3/`:

```
Data/Phase 1/Step 3/
├── economic_data/
│   ├── dcs_paddy_district_yields_timeseries.csv # Historical Maha & Yala paddy yields (kg/ha)
│   ├── dcs_highland_crops_production.csv        # Cash crops (onion, potato, chili, maize) by district
│   ├── dcs_farmgate_producer_prices.csv         # Producer farmgate commodity prices (LKR/kg)
│   ├── crop_cultivation_cost_benchmarks.json    # Cost of production per acre (labor, seeds, inputs)
│   └── district_seasonal_crop_returns.json      # Precomputed net returns per acre per district/season
└── scrapers/
    ├── scrape_dcs_paddy_yields.py               # Automated PDF scraper for DCS seasonal paddy tables
    ├── scrape_dcs_highland_crops.py             # Scraper for HTML highland crop statistics
    ├── extract_farmgate_prices.py               # Parser for Statistical Abstract Table 8.15
    └── build_economic_ranking_engine.py         # Multi-objective profitability calculator
```

---

### 3.1 `dcs_paddy_district_yields_timeseries.csv` Schema
| Column Name | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `season` | VARCHAR | 2024-2025 Maha | Cultivation season (Maha / Yala) |
| `season_type` | VARCHAR | Maha | Macro season (`Maha` or `Yala`) |
| `district` | VARCHAR | Anuradhapura | Administrative District |
| `sown_extent_ha` | FLOAT | 128500.0 | Total sown extent in hectares |
| `harvested_extent_ha` | FLOAT | 124200.0 | Net harvested extent in hectares |
| `yield_major_irrigation_kg_ha` | FLOAT | 5250.0 | Average yield under major irrigation |
| `yield_minor_irrigation_kg_ha` | FLOAT | 4320.0 | Average yield under minor irrigation |
| `yield_rainfed_kg_ha` | FLOAT | 3650.0 | Average yield under rainfed conditions |
| `yield_total_kg_ha` | FLOAT | 4980.0 | Overall district average yield |
| `production_mt` | FLOAT | 618516.0 | Total district production in metric tons |

---

### 3.2 `dcs_farmgate_producer_prices.csv` Schema
| Column Name | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `crop_id` | VARCHAR | big_onion | Standardized crop key |
| `crop_name_en` | VARCHAR | Big Onion | English crop name |
| `crop_name_si` | VARCHAR | ලොකු ලූණු | Sinhala crop name |
| `crop_name_ta` | VARCHAR | பெரிய வெங்காயம் | Tamil crop name |
| `unit` | VARCHAR | kg | Pricing measurement unit |
| `maha_avg_price_lkr` | FLOAT | 240.50 | Average Maha farmgate price ($\text{LKR/kg}$) |
| `yala_avg_price_lkr` | FLOAT | 185.00 | Average Yala farmgate price ($\text{LKR/kg}$) |
| `annual_avg_price_lkr` | FLOAT | 212.75 | Baseline annual average price |
| `price_volatility_idx` | FLOAT | 0.26 | Historical seasonal price volatility coefficient |

---

### 3.3 `crop_cultivation_cost_benchmarks.json` Schema
```json
{
  "crop_id": "chili",
  "cost_per_acre_lkr": {
    "land_preparation": 45000,
    "seed_and_nursery": 35000,
    "fertilizer_and_manure": 75000,
    "crop_protection_chemicals": 60000,
    "hired_labor_and_harvesting": 180000,
    "total_production_cost_per_acre": 395000
  },
  "benchmark_yield_kg_per_acre": {
    "dry_zone_irrigated": 2800,
    "intermediate_zone": 2400,
    "wet_zone": 1900
  },
  "source": "DOA Socio Economics and Planning Centre (SEPC) Cost of Cultivation Studies"
}
```

---

## 4. Execution Plan: Step-by-Step Data Extraction

### Phase 1: Automated DCS Paddy PDF Scraping (`scrape_dcs_paddy_yields.py`)
1. **Target Identification:**
   * Fetch `https://www.statistics.gov.lk/Agriculture/StaticalInformation/PaddyStatistics`.
   * Extract all seasonal links matching `PaddyStatsPages/<SEASON>_Metric.pdf`.
   * Download the PDF reports for the last 10 seasons (covering 2020 to 2025).
2. **Tabular PDF Extraction:**
   * Use `pypdf` / `pdfplumber` to extract the district rows:
     `[District, Gross Sown, Net Harvested, Major Irr Yield, Minor Irr Yield, Rainfed Yield, Total Yield, Production]`.
   * Convert acres/bushels to metric $\text{kg/ha}$ and $\text{MT}$.
3. **Rolling Average Calculation:**
   * Compute the 3-season rolling average yield for each district under both Irrigated and Rainfed conditions:
     $$\hat{Y}_{\text{paddy}, d, \text{irrigated}} = \frac{1}{3}\sum_{t=1}^3 Y_{\text{major}, d, t}$$
4. **Export:** Save consolidated time series to `Data/Phase 1/Step 3/economic_data/dcs_paddy_district_yields_timeseries.csv`.

---

### Phase 2: DCS Highland Crop HTML Table Ingestion (`scrape_dcs_highland_crops.py`)
1. **Target URLs:**
   * Big Onion: `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/BigOnion`
   * Potato: `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/Potato`
   * Cassava: `https://www.statistics.gov.lk/Agriculture/StaticalInformation/Highlandcrops/cassava`
   * Seasonal Crops: `https://www.statistics.gov.lk/Agriculture/StaticalInformation/SeasonalCrops`
2. **Parsing Logic:**
   * Fetch pages via standard HTTP GET with browser headers.
   * Parse HTML tables to extract district-wise extent ($\text{ha}$) and production ($\text{MT}$).
   * Compute average productivity ($\text{kg/ha}$ and $\text{kg/acre}$) per district for each crop.
3. **Export:** Save consolidated table to `Data/Phase 1/Step 3/economic_data/dcs_highland_crops_production.csv`.

---

### Phase 3: Agricultural Farmgate Price Ingestion (`extract_farmgate_prices.py`)
1. **Target Document:**
   * `https://www.statistics.gov.lk/abstract2024/CHAP8/8.15.pdf` (Statistical Abstract Table 8.15).
2. **Extraction Logic:**
   * Download the PDF and parse commodity price rows ($\text{LKR/kg}$).
   * Map commodities to standardized crop keys (`rice_samba`, `rice_nadu`, `maize`, `chili`, `big_onion`, `potato`, `cassava`, `cowpea`, `green_gram`).
   * Extract seasonal price variations (Maha price vs. Yala price) to model price drops during peak harvest windows.
3. **Export:** Save to `Data/Phase 1/Step 3/economic_data/dcs_farmgate_producer_prices.csv`.

---

## 5. Economic Prioritization & Multi-Objective Ranking Formulation

The final recommendation pipeline integrates the outputs of all three stages to generate a ranked list of crops:

```
[ Candidate Crops passing Stage 1 & Stage 2 ]
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. Historical District Yield Estimation (DCS)               │
│    • Retrieve 3-year rolling average yield for district d:  │
│      Yield_est (kg/acre) = District_Yield(c, d, season)     │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. Expected Gross Revenue Calculation (DCS Prices)          │
│    • Gross_Rev = Yield_est * Farmgate_Price(c, season)      │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Net Economic Profit Estimation (SEPC Cost Models)        │
│    • Net_Profit = Gross_Rev - Cultivation_Cost(c, d)        │
│    • Normalized Profit Score: S_econ in [0, 1]              │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. Final Multi-Objective Ranking Optimization               │
│    Score(c) = w_agri * Compatibility_ML(c) + w_econ * S_econ│
└─────────────────────────────────────────────────────────────┘
```

### Detailed Mathematical Formulations

#### 1. Expected Yield per Acre ($\hat{Y}_{c, d, s}$)
For crop $c$ in district $d$ during season $s \in \{\text{Maha}, \text{Yala}\}$:
$$\hat{Y}_{c, d, s} = \frac{\text{DistrictYield}_{\text{kg/ha}}(c, d, s)}{2.471}$$

#### 2. Expected Gross Revenue ($\text{GR}_{c, d, s}$)
$$\text{GR}_{c, d, s} = \hat{Y}_{c, d, s} \times \hat{P}_{c, s}$$
Where $\hat{P}_{c, s}$ is the farmgate producer price in $\text{LKR/kg}$ for season $s$.

#### 3. Expected Net Profit per Acre ($\Pi_{c, d, s}$)
$$\Pi_{c, d, s} = \text{GR}_{c, d, s} - \text{Cost}_{c}$$
Where $\text{Cost}_{c}$ is the standard cost of cultivation per acre from SEPC benchmarks.

#### 4. Normalized Economic Score ($S_{\text{econ}}(c)$)
To combine profit with agronomic probability without scale distortion, profits are normalized using Min-Max scaling across all eligible candidates:
$$S_{\text{econ}}(c) = \frac{\Pi_{c, d, s} - \min_{k} \Pi_{k, d, s}}{\max_{k} \Pi_{k, d, s} - \min_{k} \Pi_{k, d, s} + \epsilon}$$

#### 5. Final Composite Ranking Index ($R_c$)
$$R_c = \alpha \cdot \text{Compatibility}_{ML}(c) + (1 - \alpha) \cdot S_{\text{econ}}(c)$$
* Default weight: $\alpha = 0.55$ (gives slight priority to agronomic safety over pure monetary return).
* If soil health exhibits marginal stress ($EC \approx 1.8$ or $pH \approx 5.2$), $\alpha$ dynamically increases to $0.80$ to prioritize crop resilience over riskier high-value cash crops.

---

## 6. Verification & Quality Acceptance Criteria

| Validation Check | Target Metric | Acceptance Condition |
| :--- | :--- | :--- |
| **DCS Paddy PDF Scraping** | Seasons 2020–2025 across 25 districts | $100\%$ row extraction with valid $\text{kg/ha}$ yields for Major, Minor, and Rainfed conditions. |
| **Highland Crops Coverage** | Big Onion, Potato, Cassava, Maize, Chili | Extracted district records reconcile with national total figures within $1\%$ margin. |
| **Farmgate Price Completeness** | Major staple and cash crop pricing | No missing values in $\text{LKR/kg}$ baseline table. |
| **Ranking Engine Feasibility** | Anuradhapura Yala season evaluation | Big Onion and Maize rank high in profitability; Paddy ranks with steady returns but lower profit margin than Big Onion. |
| **Negative Margin Rejection** | Highland crops with severe district yield deficits | If $\Pi_{c, d, s} < 0$, recommendation includes a financial hazard warning flag. |
