# Phase 1 — Step 1: Exploratory Data Analysis (EDA) Report
## Spatial & Physiological Hard-Rule Pre-Planting Pipeline

---

## 1. Executive Summary & Purpose

In the **AgriTech Smart Soil Telemetry & Decision Support System**, Phase 1 (Pre-Planting Crop Selection) operates as a three-stage sequential pipeline. **Step 1** provides the **Deterministic Spatial & Physiological Filters**:

```
[Raw Probe Telemetry: pH, EC, Moisture] + [GPS (Lat, Lon) OR GND Selection]
                                   │
                                   ▼
         ┌────────────────────────────────────────────────────────┐
         │ Gate 1: Spatial AER Boundary Mapping                   │
         │ - Offline Point-in-Polygon (GPS -> AER Zone)           │
         │ - Fallback: GND Administrative Lookup (Dropdowns)      │
         │ - Retrieves: Climate, Soil, Terrain & DOA Crop Matrix  │
         └─────────────────────────┬──────────────────────────────┘
                                   │
                                   ▼
         ┌────────────────────────────────────────────────────────┐
         │ Gate 2: Physiological Hard-Rule Rejection Filter       │
         │ - Query FAO EcoCrop & DOA Physiological Thresholds     │
         │ - Reject if pH < pH_min OR pH > pH_max                │
         │ - Reject if EC > EC_max (Salinity Osmotic Stress)      │
         │ - Reject if Soil Waterlogged & Crop intolerance        │
         └─────────────────────────┬──────────────────────────────┘
                                   │
                                   ▼
         [ Vetted Viable Crop Candidates -> Forwarded to Step 2 ML Engine ]
```

This ensures that black-box machine learning models (Step 2) and economic revenue optimizers (Step 3) **never** recommend biologically impossible or climatically unviable crops to a farmer (e.g., advising tea in dry lowland saline soil, or upland onions in waterlogged clay).

---

## 2. Step 1 Dataset Inventory

| Dataset Identifier | File Path | Format | Size | Total Records / Entities | Primary Managing Entity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AER Spatial Boundaries** | `spatial/nrmc_aer_boundaries.geojson` | GeoJSON (WGS84) | 6.48 MB | 347 Polygons (46 AERs) | NRMC (Natural Resources Management Centre) |
| **AER Regional Summary** | `spatial/aer_summary.json` | JSON | 79.2 KB | 48 Zones (46 + transitions) | NRMC & DOA Agronomy Division |
| **Field GND Soil Mapping** | `administrative/srilanka_gnd_soil_aer_mapping.csv` | CSV | 1.54 MB | 10,834 GN Divisions | DOA Crop Suitability Division |
| **Edge Relational Database** | `administrative/srilanka_agri_admin_lookup.sqlite` | SQLite (Indexed) | 2.54 MB | 4 Relational Tables | Compiled Local Edge Store |
| **Crop Physiological Limits** | `physiological/crop_physiological_limits.json` | JSON | 22.3 KB | 41 Canonical Crops | FAO EcoCrop / DOA HORDI / RRDI / FCRDI |
| **Multilingual Taxonomy** | `physiological/crop_dictionary.json` | JSON | 13.0 KB | 41 Canonical Crops | Sri Lankan Agronomic Taxonomy Standard |

---

## 3. Deep Exploratory Analysis by Domain

### 3.1 Spatial Datasets (`spatial/`)

#### 1. `nrmc_aer_boundaries.geojson`
* **Geometry Breakdown:** 347 features consisting of:
  * 115 Simple Polygons
  * 232 MultiPolygons (complex coastal archipelagos, river deltas, and fragmented terrain zones)
* **Coordinate Reference System:** EPSG:4326 (WGS84 Latitude/Longitude).
* **Attribute Schema per Feature:**
  * `zone_code`: Official AER identifier (e.g., `DL1b`, `IL1a`, `WM2a`, `WU1`).
  * `zone_name`: Full descriptive regional name (e.g., "Dry Zone Low Country 1b").
  * `soil_type`: Dominant soil associations (e.g., *Reddish Brown Earths & Low Humic Gley Soils*).
  * `terrain`: Landscape classification (Undulating, Rolling, Hilly, Flat, Steeply Dissected).
  * `rainfall_expectancy_mm`: 75% rainfall expectancy threshold ($>900\text{ mm}$, $>1400\text{ mm}$, etc.).
  * `suitable_cash_crops`, `suitable_field_crops`, `suitable_fruits`, `suitable_perennials`: Verified DOA crop lists.

#### 2. `aer_summary.json`
* **Zone Coverage:** 48 unique zones (46 standard AER zones + 2 transition boundaries `DL3&DL4`, `DL1c/DL1b`).
* **Climatic Zone Distribution:**
  * **Dry Zone:** 13 regions (e.g., `DL1a` to `DL5`) — Characterized by $< 1,750\text{ mm}$ mean annual rainfall and distinct dry periods.
  * **Intermediate Zone:** 20 regions (`IL1a` to `IL3`, `IM1a` to `IM3c`, `IU1` to `IU3e`) — Rainfall between $1,750 - 2,500\text{ mm}$.
  * **Wet Zone:** 15 regions (`WL1a` to `WL3`, `WM1a` to `WM3b`, `WU1` to `WU3`) — Rainfall $> 2,500\text{ mm}$ without pronounced dry spells.
* **Elevation Zone Distribution:**
  * **Low Country ($< 300\text{ m}$ MSL):** 23 regions
  * **Mid Country ($300 - 900\text{ m}$ MSL):** 14 regions
  * **Up Country ($> 900\text{ m}$ MSL):** 11 regions
* **Crop Diversity per Zone:**
  * Zones with highest crop diversity: `DL3` (34 crops), `WU3` (33 crops), `IM2a` (33 crops), `DL1a` (32 crops).

---

### 3.2 Administrative Datasets (`administrative/`)

#### 1. `srilanka_gnd_soil_aer_mapping.csv`
* **Total Volume:** 10,834 Grama Niladhari (GN) divisions across 23 administrative districts and 735 Agriculture Instructor (AI) ranges.
* **Data Integrity:**
  * `district`: 0 missing values ($100\%$ complete).
  * `ai_range`: 0 missing values ($100\%$ complete).
  * `gnd_name`: 15 blank entries out of 10,834 ($99.86\%$ completeness).
  * `aer_code`: 0 missing values ($100\%$ complete).
  * `terrain`: 0 missing values ($100\%$ complete).
  * `major_soil`: 0 missing values ($100\%$ complete).
  * `annual_rf_mm`: 0 missing values ($100\%$ complete).
* **Top Districts by GND Representation:**
  1. Kurunegala: 1,618 GNDs
  2. Kandy: 1,161 GNDs
  3. Kalutara: 763 GNDs
  4. Nuwara Eliya: 751 GNDs
  5. Galle: 659 GNDs
  6. Hambantota: 633 GNDs
  7. Matara: 618 GNDs
  8. Kegalle: 595 GNDs
  9. Colombo: 558 GNDs
  10. Matale: 516 GNDs
* **Topographic Terrains (Top 5):**
  * Undulating: 1,548 GNDs
  * Rolling, Undulating, Flat: 1,412 GNDs
  * Rolling, Undulating & Flat: 1,090 GNDs
  * Steeply dissected, hilly & rolling: 992 GNDs
  * Rolling, undulating & hilly: 932 GNDs
* **Dominant Soil Associations (Top 5):**
  * Red Yellow Podzolic, Reddish Brown Latosolic & Low Humic Gley: 1,175 GNDs
  * Reddish Brown Earth & Low Humic Gley Soils: 1,042 GNDs
  * Red Yellow Podzolic with semi-prominent A1 horizon & LHG: 932 GNDs
  * RYP, strongly mottled sub-soil, LHG, RBL & Regosol: 873 GNDs
  * Reddish Brown Latosolic, Immature Brown Loam & LHG: 653 GNDs

#### 2. `srilanka_agri_admin_lookup.sqlite`
* **Architecture:** Offline, read-optimized relational SQLite database (2.54 MB).
* **Tables & Indexed Schema:**
  1. `gnd_lookup`: Indexed on `(gnd_name)`, `(district)`, `(ai_range)`, `(aer_code)` for sub-millisecond query latency.
  2. `aer_metadata`: Primary key on `zone_code`, storing serialized JSON lists of suitable cash crops, field crops, fruits, and perennials.
  3. `crop_physiological_limits`: Primary key on `crop_id`, holding numerical $pH, EC$, drainage, and texture criteria.
  4. `crop_dictionary`: Primary key on `crop_id`, storing trilingual names and synonyms.

---

### 3.3 Physiological & Botanical Datasets (`physiological/`)

#### 1. `crop_physiological_limits.json`
* **Total Crops Profiled:** 41 distinct crop entities covering field cereals, cash condiments, vegetables, highland tubers, pulses, and plantation crops.
* **Drainage & Waterlogging Tolerance:**
  * **Waterlogging Tolerant:** Exactly 1 crop — **Lowland Paddy (Rice)** (`waterlogging_tolerance: true`, `drainage_tolerance: "poorly_drained"`).
  * **Intolerant (Well-Drained Required):** 40 crops ($97.6\%$) — Waterlogging will induce root hypoxia, Pythium damping-off, or bacterial wilts.
* **Soil Acidity ($pH$) Parameters:**
  * Absolute Minimum $pH$: 4.0 (Tea), 4.2 (Pineapple, Ceylon Cinnamon, Rubber), 4.5 (Cassava).
  * Absolute Maximum $pH$: 8.5 (Palmyrah, Beetroot).
  * Mean Minimum $pH$: 5.30 $\pm$ 0.48.
  * Mean Maximum $pH$: 7.27 $\pm$ 0.58.
  * Optimal $pH$ Median: $6.0 - 6.8$ for standard cash crops (Chili, Tomato, Big Onion, Maize).
* **Salinity ($EC$) Limits ($EC_{max}$ in $\text{dS/m}$):**
  * Highest Salinity Tolerance: Palmyrah ($2.5\text{ dS/m}$), Pomegranate ($2.5\text{ dS/m}$), Coconut ($2.0\text{ dS/m}$), Lowland Paddy ($2.0\text{ dS/m}$), Beetroot ($2.0\text{ dS/m}$).
  * Moderate Tolerance: Big Onion ($1.5\text{ dS/m}$), Red Onion ($1.4\text{ dS/m}$), Tomato ($1.3\text{ dS/m}$).
  * High Salinity Sensitivity: Chili ($1.2\text{ dS/m}$), Green Gram ($1.0\text{ dS/m}$), Black Gram ($1.0\text{ dS/m}$), Strawberry ($1.0\text{ dS/m}$).

#### 2. `crop_dictionary.json`
* **Canonical Crop Taxonomy:** 41 unified entities.
* **Linguistic Parity:** 100% of crops have verified English, Sinhala, and Tamil names.
* **Synonym & Alias Normalization:** Contains 150+ aliases mapping regional and vernacular terms (e.g., `Bath`, `Nadu`, `Samba` $\rightarrow$ `lowland_paddy`; `Large Oniun`, `Bombay Onion` $\rightarrow$ `big_onion`; `Manioc` $\rightarrow$ `cassava`).

---

## 4. How the System Uses Step 1 Data

```
                         [ Farmer Telemetry & Context ]
                       (Lat, Lon) OR (District, AI, GND)
                           + Measured [pH, EC, Moisture]
                                        │
                                        ▼
             ┌──────────────────────────────────────────────────────┐
             │ Step 1.1: Resolve Geographic Context (AER)           │
             └──────────────────────────────────────────────────────┘
               • Option A (GPS): Run Ray-Casting Point-in-Polygon
                 against nrmc_aer_boundaries.geojson (O(1) bbox check).
               • Option B (Manual): Query gnd_lookup in SQLite
                 WHERE district = ? AND gnd_name = ?.
               • Result: Assigned AER (e.g., "DL1b").
                                        │
                                        ▼
             ┌──────────────────────────────────────────────────────┐
             │ Step 1.2: Retrieve Candidate Crops                   │
             └──────────────────────────────────────────────────────┘
               • Query aer_metadata WHERE zone_code = "DL1b".
               • Output: 30 candidate crops verified by DOA for DL1b.
                                        │
                                        ▼
             ┌──────────────────────────────────────────────────────┐
             │ Step 1.3: Execute Physiological Gate                 │
             └──────────────────────────────────────────────────────┘
               • For each candidate crop in DL1b:
                 - Reject if measured pH < crop.ph_min OR pH > crop.ph_max
                 - Reject if measured EC > crop.ec_max_ds_m
                 - Reject if moisture = "saturated" AND NOT waterlogging_tolerant
                                        │
                                        ▼
             [ Filtered Viable Crop Candidates (e.g., 8-12 crops) ]
                                        │
                                        ▼
                 Passed to Step 2 (Machine Learning Vector Proximity)
```

---

## 5. Cross-Verification & Acceptance Testing Results

Using the built-in test harness in `scrapers/build_stage1_database.py`:
1. **Spatial Coordinates Accuracy:**
   * Anuradhapura `[8.3114, 80.4037]` $\rightarrow$ Correctly resolved to `DL1b`.
   * Kandy `[7.2906, 80.6337]` $\rightarrow$ Correctly resolved to `WM2b`.
   * Jaffna `[9.6615, 80.0255]` $\rightarrow$ Correctly resolved to `DL3`.
   * Colombo `[6.9271, 79.8612]` $\rightarrow$ Correctly resolved to `WL1a`.
2. **Deterministic Gate Evaluation:**
   * **Test Case A (Acidic Soil: $pH=4.8, EC=0.4$ in Anuradhapura `DL1b`):**
     * Rejected: Chili ($pH_{min}=5.8$), Big Onion ($pH_{min}=6.0$), Maize ($pH_{min}=5.5$).
     * Passed: Acid-tolerant crops; generated alert: *Agricultural lime / dolomite needed*.
   * **Test Case B (Saline Soil: $pH=7.2, EC=2.3\text{ dS/m}$ in Kalpitiya `DL3`):**
     * Rejected: Chili ($EC_{max}=1.2$), Tomato ($EC_{max}=1.3$), Red Onion ($EC_{max}=1.4$).
     * Passed: Palmyrah, Pomegranate; generated alert: *Field flushing required*.
   * **Test Case C (Waterlogged Soil in Kurunegala `IL1a`):**
     * Rejected: All upland crops (Chili, Tomato, Maize, Legumes).
     * Passed: Lowland Paddy (Rice).

---

## 6. Next Steps for Pipeline Integration
* Feed the surviving candidates from Step 1 into **Step 2 (ML Feature Matcher)**, which scores each candidate against continuous $N, P, K$, temperature, and humidity vectors.
* Feed the top scored candidates into **Step 3 (DCS Historical Economic Engine)** for seasonal gross-margin ranking.
