# Pre-Planting Pipeline (Stage 2): Data Extraction & Ingestion Blueprint
## ML Scoring Engine, Agronomic Target Vectors & National Soil Fertility Benchmarks

---

## 1. Executive Overview & Scope

According to the system architecture outlined in [`1. agritech_hackathon_system_architecture.md`](./1.%20agritech_hackathon_system_architecture.md), **Track 1 Stage 2** implements the **Machine Learning Scoring Engine & Nutrient Proximity Matching**, while establishing the foundation for **Track 2 (In-Season Crop Health & Nutrient Management)**.

Once candidate crops pass the Stage 1 Spatial & Physiological hard-rule filter, Stage 2 scores their compatibility against measured soil telemetry ($N, P, K$, $pH$, $EC$, moisture) and local climatic indicators (temperature, humidity, rainfall). 

To ensure the system avoids "black-box" hallucinations and delivers agronomically sound recommendations calibrated to Sri Lankan agriculture, Stage 2 requires four complementary datasets:
1. **Empirical ML Training Space:** Continuous multi-class data mapping $(N, P, K, pH, \text{temp}, \text{humidity}, \text{rainfall}) \rightarrow \text{Crop}$ for generalized probability estimation.
2. **Official Varietal Paddy Fertilizer Schedules (RRDI):** Prescribed $N, P, K$ and $\text{ZnSO}_4$ staged split application baselines for 3-month, 3.5-month, and 4-month rice cultivars across irrigated vs. rainfed hydrological conditions in Dry, Intermediate, and Wet zones.
3. **Highland & Vegetable Crop Management Guidelines (HORDI):** Baseline $NPK$ split rates for cash crops (chili, tomato, onion, brinjal, cucurbits) and official calibration standards for **portable soil test kits / telemetry probes**.
4. **National Paddy Soil Fertility Survey (DOA):** Laboratory-analyzed baseline measurements ($pH$, $EC$, Olsen $P$, exchangeable $K$, $Mg$, micronutrients, and heavy metals) across **2,856 georeferenced survey grid points** spanning all 25 administrative districts.

This document outlines the extraction, reverse-engineering, scraping, and normalization blueprint for acquiring and structuring these datasets.

---

## 2. Source Inventory & Reverse-Engineered Architecture

```
┌───────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   STAGE 2 DATA SOURCES                                        │
└───────┬───────────────────────────────┬───────────────────────────────┬───────────────────────┘
        │                               │                               │
        ▼                               ▼                               ▼
[ Kaggle Precision Ag ]      [ RRDI & HORDI Guidelines ]         [ National Soil Fertility ]
• 2,200 continuous rows      • 4 Hydrological Rice Portals       • 14 Soil Parameter Webmaps
• 22 Multi-class Crops       • 3 Varietal Durations              • 2,856 Laboratory Grid Points
• Multi-factor Telemetry     • 5 Staged Split Timings            • District Chemical Distributions
• Probabilistic Baseline     • On-Site Soil Test Kit Manuals     • Literature Critical Limits
        │                               │                               │
        └───────────────────────┬───────┴───────────────────────────────┘
                                │
                                ▼
        ┌───────────────────────────────────────────────┐
        │        AUTOMATED INGESTION & PIPELINE         │
        └───────────────────────┬───────────────────────┘
                                │
        ┌───────────────────────┴───────────────────────┐
        ▼                                               ▼
[ ML Scoring & Target Vectors ]                [ National Soil Survey DB ]
• crop_recommendation_kaggle.csv               • srilanka_soil_fertility_2856_points.csv
• rrdi_rice_fertilizer_schedules.json          • district_soil_fertility_baselines.json
• hordi_vegetable_nutrient_matrices.json       • soil_critical_limits.json
• srilankan_crop_nutrient_benchmarks.csv       • SQLite relational database tables
```

---

### 2.1 Kaggle Precision Agriculture Crop Recommendation Dataset
* **Source:** `https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset`
* **Format:** Tabular CSV (2,200 records, 8 attributes).
* **Attributes:** Continuous numeric columns:
  * `N` (Ratio of Nitrogen content in soil)
  * `P` (Ratio of Phosphorus content in soil)
  * `K` (Ratio of Potassium content in soil)
  * `temperature` (in $^\circ\text{C}$)
  * `humidity` (relative humidity in $\%$)
  * `ph` (soil $pH$ value)
  * `rainfall` (rainfall in $\text{mm}$)
  * `label` (Target crop name, 22 classes: rice, maize, chickpea, kidneybeans, pigeonpeas, mothbeans, mungbean, blackgram, lentil, pomegranate, banana, mango, grapes, watermelon, muskmelon, apple, orange, papaya, coconut, cotton, jute, coffee).
* **Role in Pipeline:** Serves as the continuous feature-space foundation to train a multi-class probabilistic classifier (Random Forest / LightGBM) outputting baseline proximity percentages.

---

### 2.2 DOA / RRDI Rice Nutrient Recommendation Guidelines
* **Master Portal:** `https://doa.gov.lk/rrdi_fertilizerrecomendation/`
* **Underlying Architecture:**
  The portal links to 4 distinct zone-specific sub-portals, each serving structured HTML tables:
  1. `https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_izdz/`: Intermediate & Dry Zone (Irrigated)
  2. `https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_izdz/`: Intermediate & Dry Zone (Rainfed)
  3. `https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_wz/`: Wet Zone (Irrigated)
  4. `https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_wz/`: Wet Zone (Rainfed)
* **Extracted Attributes:**
  Each sub-portal provides exact stage-by-stage chemical fertilizer split schedules in $\text{kg/ha}$:
  * **Cultivar Durations:** 3 Month, 3.5 Month, and 4 Month cultivars.
  * **Application Timings:**
    * Basal (Land Preparation)
    * Top Dressing 1 (2 Weeks after sowing/planting)
    * Top Dressing 2 (4 Weeks)
    * Top Dressing 3 / Panicle Initiation (6–8 Weeks)
    * Heading (7–9 Weeks)
  * **Commercial Fertilizer Types:** Urea ($46\%\text{ N}$), Triple Super Phosphate (TSP, $46\%\text{ P}_2\text{O}_5$), Muriate of Potash (MOP, $60\%\text{ K}_2\text{O}$), and Zinc Sulphate ($\text{ZnSO}_4 \cdot 7\text{H}_2\text{O}, 21\%\text{ Zn}$).
* **Reference Literature:** Official 2013 Fertilizer Recommendation Booklet (hosted on Google Drive: `1_3IzlrVF10Av2mlhrGlobinCuXOQDsTr`).

---

### 2.3 HORDI Vegetable & Horticultural Crop Management Guidelines
* **Master Portal:** `https://doa.gov.lk/hordi-download-guidelines-2/`
* **Underlying Architecture:**
  The portal hosts official Department of Agriculture extension documents directly via Google Drive endpoints.
* **Key Extracted Documents:**
  1. **`Fertilizer Recommendations for Hybrid Vegetables 1.pdf`** (`Package 1`, Drive ID: `1I3Vwb2YCnIrdaQ2dklfCNjH0RsvK52hL`):
     * Specifies basal and split application matrices for high-value highland crops: **Tomato, Chili, Capsicum, Brinjal, Cabbage, Cauliflower, and Cucurbits**.
  2. **`Recommendation for on-site fertilization through soil test kits - sinhala.pdf`** (Drive ID: `17rfZmdCNI_uZ7dL6WT8MzjhYOoAEmyL2`) and Tamil edition (Drive ID: `1O1-OWllCP9lZqay9WoYwvDy19PX9nQdc`):
     * **Direct Handheld Probe Relevance:** Specifically formulated by DOA researchers for **portable electronic soil test kits and telemetry probes**, providing the official rating brackets (Very Low, Low, Medium, High) to translate sensor readings into fertilizer adjustments.
  3. **Crop Packages:** Yard Long Bean (`15gLf2OJSrvFM0O3WLcAZ_LjUr4TBN2G6`), Mukunuwenna (`1o76ZoagD4xCX9nhmQWYu3TrZLFtkS-vd`), Gotukola (`18JTgapBAekzIA1g-odcgXXMsF7pEbGr0`).

---

### 2.4 National Paddy Soil Fertility Maps Portal
* **Master Portal:** `https://doa.gov.lk/soil-fertility-map/`
* **Underlying Architecture:**
  The portal links to 14 ArcGIS Online Instant Apps and Webmaps. Underneath each app lies an identical geographic survey grid containing **2,856 laboratory-analyzed soil sampling points** across all 25 districts in Sri Lanka.
* **Monitored Soil Parameters:**
  * **Soil Reaction ($pH$):** ArcGIS Item `968669c100fc481598c48a9163b67f05` (App `6eb1613d2d694198bc4b6b8372fc1fc6`)
  * **Electrical Conductivity ($EC$):** `https://arcg.is/0Wubja`
  * **Available Phosphorus (Olsen $P$):** App `11f5a7da064c4c259cf9bc5639a56424`
  * **Exchangeable Potassium ($K$ - $CaCl_2$):** `https://arcg.is/1fWHSS`
  * **Exchangeable Potassium ($K$ - Ammonium Acetate):** App `5fc0cfec2ae3460e9cf9e100081bbabc`
  * **Magnesium ($Mg$):** `https://arcg.is/0vDWH8`
  * **Micronutrients & Heavy Metals:** Zinc ($Zn$), Copper ($Cu$), Iron ($Fe$), Manganese ($Mn$), Sodium ($Na$), Aluminium ($Al$), Cobalt ($Co$).
* **Attributes per Sampling Point (Sample Record):**
  * `Sample_No`, `Grid_ID`, `District` (all 25 administrative districts)
  * `X`, `Y` (National Grid coordinates)
  * `ZONE` / `AGRO_ECO_R` (e.g., `DL2a`, `WM1b`, `IL1a`)
  * `CLIMATIC_Z` (DRY ZONE, INTERMEDIATE ZONE, WET ZONE)
  * `AGRO_ECO_Z` (LOW COUNTRY, MID COUNTRY, UP COUNTRY)
  * `ANNUAL_RF` (Annual 75% rainfall expectancy in $\text{mm}$)
  * `TERRAIN` (Undulating, Rolling, Flat, Hilly)
  * `MAJOR_SOIL` (e.g., *Reddish Brown Earths & Low Humic Gley Soils*, *Noncalcic Brown*)
  * `Subgroup`, `GreGrp`, `Order_`, `Series` (Soil taxonomy: Alfisols, Ultisols, Inceptisols)
  * `LAND_USE` (Rainfed Upland, Irrigated Paddy, Scrub, Forest)
  * `PH` / `_` (Empirical measured chemical range, e.g., `4 - 5`, `5 - 6`, `6 - 7`)
* **Reference Literature PDFs:**
  * `Critical-values-reported-in-the-literature-1.pdf` (`https://doa.gov.lk/wp-content/uploads/2023/02/Critical-values-reported-in-the-literature-1.pdf`)
  * `Distribution-of-elements-in-soil-samples-collected.pdf` (`https://doa.gov.lk/wp-content/uploads/2023/03/Distribution-of-elements-in-soil-samples-collected.pdf`)
  * `Information-for-the-users.pdf` (`https://doa.gov.lk/wp-content/uploads/2023/02/Information-for-the-users.pdf`)

---

## 3. Target File Schema & Directory Structure

All extracted datasets, baseline vectors, and scrapers will be placed in the `Data/` folder following this directory layout:

```
Data/
├── ml_training/
│   ├── crop_recommendation_kaggle.csv          # 2,200 rows raw Kaggle training data
│   └── srilankan_crop_nutrient_benchmarks.csv  # Calibrated target NPK vectors for Sri Lankan crops
├── agronomic_schedules/
│   ├── rrdi_rice_fertilizer_schedules.json     # 4 hydrological zones, 3 cultivars, 5 staged splits
│   └── hordi_vegetable_nutrient_matrices.json  # Highland crops NPK split rates & probe brackets
├── national_soil_survey/
│   ├── srilanka_soil_fertility_2856_points.csv # Consolidated 2,856 soil survey points
│   ├── district_soil_fertility_baselines.json  # Mean, median, and IQR of pH, EC, P, K per district
│   └── soil_critical_deficiency_limits.json    # Official DOA critical limits (P < 10 ppm, etc.)
└── scrapers/
    ├── scrape_rrdi_tables.py                   # Automated scraper for 4 RRDI HTML tables
    ├── download_hordi_guidelines.py            # Automated downloader for Google Drive PDFs
    └── scrape_soil_fertility_arcgis.py         # Consolidated extractor for 2,856 survey points
```

---

### 3.1 `rrdi_rice_fertilizer_schedules.json` Schema
```json
{
  "zone_condition": "intermediate_dry_zone_irrigated",
  "cultivar_duration": "3_month",
  "recommended_varieties": ["Bg 300", "Bg 310", "Bw 367"],
  "total_requirements_kg_per_ha": {
    "urea": 225,
    "tsp": 55,
    "mop": 60,
    "zinc_sulphate": 5
  },
  "split_applications": [
    {
      "stage": "basal",
      "timing_weeks": 0,
      "urea_kg_ha": 0,
      "tsp_kg_ha": 55,
      "mop_kg_ha": 0,
      "zinc_sulphate_kg_ha": 5
    },
    {
      "stage": "top_dressing_1",
      "timing_weeks": 2,
      "urea_kg_ha": 50,
      "tsp_kg_ha": 0,
      "mop_kg_ha": 0,
      "zinc_sulphate_kg_ha": 0
    },
    {
      "stage": "top_dressing_2",
      "timing_weeks": 4,
      "urea_kg_ha": 75,
      "tsp_kg_ha": 0,
      "mop_kg_ha": 25,
      "zinc_sulphate_kg_ha": 0
    },
    {
      "stage": "panicle_initiation",
      "timing_weeks": 6,
      "urea_kg_ha": 65,
      "tsp_kg_ha": 0,
      "mop_kg_ha": 35,
      "zinc_sulphate_kg_ha": 0
    },
    {
      "stage": "heading",
      "timing_weeks": 7,
      "urea_kg_ha": 35,
      "tsp_kg_ha": 0,
      "mop_kg_ha": 0,
      "zinc_sulphate_kg_ha": 0
    }
  ]
}
```

---

### 3.2 `srilanka_soil_fertility_2856_points.csv` Schema
| Column Name | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `sample_no` | INT | 2 | Unique sample identifier |
| `grid_id` | INT | 286230 | National 5x5 km grid identifier |
| `district` | VARCHAR | Ampara | Administrative District |
| `x_coord` | FLOAT | 230000 | SLD99 / Kandawala X coordinate |
| `y_coord` | FLOAT | 286000 | SLD99 / Kandawala Y coordinate |
| `aer_code` | VARCHAR | DL2a | Agro-Ecological Region |
| `climatic_zone` | VARCHAR | DRY ZONE | Climatic macro-zone |
| `elevation_zone`| VARCHAR | LOW COUNTRY | Elevation category |
| `soil_series` | VARCHAR | Siyambalanduwa | Benchmark soil series name |
| `soil_order` | VARCHAR | Alfisols | USDA Soil Taxonomy Order |
| `major_soil` | VARCHAR | Reddish Brown Earths | Dominant Soil Association |
| `terrain` | VARCHAR | Undulating | Topographical classification |
| `annual_rf_mm`| INT | 1300 | 75% rainfall expectancy |
| `ph_range` | VARCHAR | 4 - 5 | Laboratory-measured $pH$ bracket |
| `ec_range` | VARCHAR | < 0.5 | Electrical Conductivity range ($\text{dS/m}$) |
| `olsen_p_ppm` | VARCHAR | < 5 | Available Phosphorus range ($\text{mg/kg}$) |
| `exch_k_ppm` | VARCHAR | 50 - 100 | Exchangeable Potassium range ($\text{mg/kg}$) |
| `mg_range` | VARCHAR | > 1.0 | Exchangeable Magnesium range ($\text{cmol(+)/kg}$) |
| `zn_ppm` | VARCHAR | < 1.0 | Available Zinc range ($\text{mg/kg}$) |

---

### 3.3 `soil_critical_deficiency_limits.json` Schema
```json
{
  "reference_standard": "DOA Soil Fertility Mapping Project (2023)",
  "deficiency_thresholds": {
    "ph": {
      "strongly_acidic": "< 5.0",
      "moderately_acidic": "5.0 - 5.5",
      "optimal": "5.5 - 6.5",
      "alkaline": "> 7.5",
      "remediation_acidic": "Apply Agricultural Lime or Dolomite at 500 - 1000 kg/ha"
    },
    "electrical_conductivity_ds_m": {
      "non_saline": "< 1.0",
      "slightly_saline": "1.0 - 2.0",
      "saline_hazard": "> 2.0",
      "remediation_saline": "Flush with clean water, improve drainage, suppress mineral fertilizer"
    },
    "available_phosphorus_olsen_p_mg_kg": {
      "very_low": "< 5",
      "low": "5 - 10",
      "medium": "10 - 20",
      "high": "> 20",
      "critical_deficiency_limit": 10.0
    },
    "exchangeable_potassium_k_mg_kg": {
      "low": "< 60",
      "medium": "60 - 120",
      "high": "> 120",
      "critical_deficiency_limit": 60.0
    },
    "available_zinc_zn_mg_kg": {
      "deficient": "< 1.0",
      "adequate": ">= 1.0",
      "remediation_deficient": "Apply 5 kg/ha Zinc Sulphate basal"
    }
  }
}
```

---

## 4. Execution Plan: Step-by-Step Data Extraction

### Phase 1: Automated RRDI HTML Table Scraping (`scrape_rrdi_tables.py`)
1. **Target URLs:**
   * `https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_izdz/`
   * `https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_izdz/`
   * `https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_wz/`
   * `https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_wz/`
2. **Extraction Logic:**
   * Send HTTP GET requests with custom `User-Agent`.
   * Parse the HTML `<table>` elements and extract rows matching age groups (`For 3 Month`, `For 3 1/2 Month`, `For 4 Month`).
   * Extract individual stage values for Urea, TSP, MOP, and Zinc Sulphate.
   * Verify mathematical consistency:
     $$\text{Total Urea} = \sum \text{Stage Urea}, \quad \text{Total TSP} = \sum \text{Stage TSP}, \quad \text{Total MOP} = \sum \text{Stage MOP}$$
3. **Output:** Write structured JSON to `Data/agronomic_schedules/rrdi_rice_fertilizer_schedules.json`.

---

### Phase 2: HORDI Document Extraction & Digitization (`download_hordi_guidelines.py`)
1. **Target Endpoints:**
   * Hybrid Vegetables Manual: Google Drive ID `1I3Vwb2YCnIrdaQ2dklfCNjH0RsvK52hL`
   * On-Site Soil Test Kit Guidelines (Sinhala): Google Drive ID `17rfZmdCNI_uZ7dL6WT8MzjhYOoAEmyL2`
   * On-Site Soil Test Kit Guidelines (Tamil): Google Drive ID `1O1-OWllCP9lZqay9WoYwvDy19PX9nQdc`
   * Legume & Greens Packages: IDs `15gLf2OJSrvFM0O3WLcAZ_LjUr4TBN2G6`, `1o76ZoagD4xCX9nhmQWYu3TrZLFtkS-vd`, `18JTgapBAekzIA1g-odcgXXMsF7pEbGr0`
2. **Extraction Logic:**
   * Download PDFs using the direct Google Drive download endpoint:
     `https://drive.google.com/uc?export=download&id=<FILE_ID>`
   * Save PDFs to `Data/agronomic_schedules/raw_pdfs/`.
   * Extract tabular target values for Tomato, Chili, Capsicum, Brinjal, and Cucurbits into `Data/agronomic_schedules/hordi_vegetable_nutrient_matrices.json`.

---

### Phase 3: National Soil Fertility Grid Point Extraction (`scrape_soil_fertility_arcgis.py`)
1. **Target Endpoints:**
   * Query the underlying ArcGIS Online Webmap JSON endpoints:
     `https://www.arcgis.com/sharing/rest/content/items/<webmap_id>/data?f=json`
   * For $pH$: Webmap ID `968669c100fc481598c48a9163b67f05` (contains 2,856 features in layer `pH`).
   * For $EC, Olsen P, K, Mg, Zn$: Extract respective webmap item IDs from the master page.
2. **Consolidation Logic:**
   * Extract all 2,856 features from the embedded `featureCollection`.
   * Join attributes on primary keys `Sample_No` and `Grid_ID`.
   * Build complete rows with geographic coordinates, soil classification, and chemical ranges.
3. **Outputs:**
   * Save the full point dataset to `Data/national_soil_survey/srilanka_soil_fertility_2856_points.csv`.
   * Compute district-level summary statistics (mean, median, interquartile range for $pH$, $EC$, $P$, $K$) and export to `Data/national_soil_survey/district_soil_fertility_baselines.json`.

---

### Phase 4: Synthesis & Machine Learning Integration

The ML Scoring Engine combines the four datasets to compute a robust compatibility score:

```
[ Sensor Telemetry: N, P, K, pH, EC ] + [ Climate Context: Temp, Humidity, Rainfall ]
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │  1. Multi-Class Classifier (Trained on Kaggle Dataset)  │
        └────────────────────────────┬────────────────────────────┘
                                     │ (Raw Probabilities: P_ML)
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │  2. Local Agronomic Target Proximity (RRDI & HORDI)     │
        └────────────────────────────┬────────────────────────────┘
          • Compare measured soil NPK against cultivar target vector:
            Similarity_NPK = exp( - || Telemetry_NPK - Target_NPK || / sigma )
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │  3. District Soil Empirical Baseline (National Survey)  │
        └────────────────────────────┬────────────────────────────┘
          • Assess whether measured values match historical regional
            fertility distribution for that district and AER.
                                     │
                                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │                 Final Hybrid Suitability                │
        │    Score = w1 * P_ML + w2 * Similarity_NPK + w3 * S_reg │
        └─────────────────────────────────────────────────────────┘
```

This hybrid approach guarantees:
1. **No hallucinations:** Recommendations are strictly anchored to crops supported by the regional climate and DOA extension recommendations.
2. **Nutrient calibration:** The model knows whether a farmer's soil is deficient relative to the exact cultivar target (e.g., $Target_N = 225\text{ kg/ha}$ for Bg 352 rice or $150\text{ kg/ha}$ for MI-2 chili).
3. **Smooth transition into Track 2:** The deficit $\Delta N = Target_N - Measured_N$ feeds directly into the fertilizer scheduling equation to calculate bags of Urea, TSP, and MOP.

---

## 5. Verification & Acceptance Criteria

| Criteria | Metric / Test | Expected Result |
| :--- | :--- | :--- |
| **RRDI Schedule Completeness** | Verify 4 zones $\times$ 3 durations $\times$ 4 fertilizer types | Exactly 48 staged split timing rows with $100\%$ mathematical balance against totals. |
| **HORDI PDF Accessibility** | Automated HTTP download test of 5 Google Drive documents | $100\%$ of PDFs successfully retrieved and verified. |
| **Soil Survey Grid Completeness**| Row count and attribute completeness in CSV | Exactly 2,856 survey points spanning all 25 administrative districts with valid coordinates. |
| **Critical Limit Consistency** | Verify against DOA Soil Science Society literature | Critical limits ($P < 10\text{ ppm}, K < 60\text{ ppm}, Zn < 1\text{ ppm}, pH < 5.0$) match official standards. |
| **End-to-End Scoring Test** | Dry Zone low-fertility telemetry input ($pH=6.2, N=40, P=6, K=45$) | Correctly ranks Bg-series paddy or chili high, while calculating exact basal TSP deficit ($P < 10\text{ ppm}$). |
