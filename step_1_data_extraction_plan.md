# Pre-Planting Pipeline (Stage 1): Data Extraction & Ingestion Blueprint

---

## 1. Executive Overview & Scope

According to the system architecture outlined in [`agritech_hackathon_system_architecture_sri_lanka_soil_datasets.md`](./agritech_hackathon_system_architecture_sri_lanka_soil_datasets.md), **Track 1 (Pre-Planting Crop Selection) Stage 1** implements the **Spatial & Physiological Filters**. 

The goal of Stage 1 is to eliminate false-positive crop recommendations before any machine learning or economic ranking occurs by evaluating two deterministic gates:
1. **Spatial Boundary Gate:** Map device GPS coordinates $(latitude, longitude)$ to the corresponding Natural Resources Management Centre (NRMC) **Agro-Ecological Region (AER)**, retrieving soil associations, terrain, rainfall expectancy, and DOA-approved candidate crops.
2. **Physiological Hard-Rule Gate:** Query physiological survival and suitability thresholds from FAO EcoCrop and Sri Lankan DOA benchmarks, rejecting candidate crops if:
   - Measured soil $pH \notin [pH_{min}, pH_{max}]$
   - Measured salinity $EC > EC_{max}$
   - Upland cash crops are assigned to poorly drained/waterlogged soils

This document defines the automated extraction, normalization, and packaging plan for transforming the public interactive government portals and GIS services into high-performance, offline-ready datasets.

---

## 2. Source Inventory & Reverse-Engineered Architecture

Our investigation identified that the target portals are backed by accessible underlying REST APIs, structured backend queries, and catalog benchmarks:

```
┌───────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   PUBLIC DATA SOURCES                                         │
└───────┬───────────────────────────────┬───────────────────────────────┬───────────────────────┘
        │                               │                               │
        ▼                               ▼                               ▼
[ ArcGIS Online / NRMC ]   [ cropsuitability.doa.gov.lk ]     [ FAO & SRICANSOL ]
• REST FeatureServer        • 25 District PHP Pages           • FAO EcoCrop Database
• 347 WGS84 Polygons        • 962 AI Ranges                   • SRICANSOL Benchmarks (NSF 3023)
• 46 Agro-Ecological Zones  • Cookie-based action.php         • Physiological Hard Bounds
• DOA Suitable Crop Lists   • 14,000+ GND Mappings            • Soil Hydrological Profiles
        │                               │                               │
        └───────────────────────┬───────┴───────────────────────────────┘
                                │
                                ▼
        ┌───────────────────────────────────────────────┐
        │        AUTOMATED INGESTION & NORMALIZATION    │
        └───────────────────────┬───────────────────────┘
                                │
        ┌───────────────────────┴───────────────────────┐
        ▼                                               ▼
[ Spatial GeoJSON Layer ]                      [ Administrative & Tabular DB ]
• nrmc_aer_boundaries.geojson                  • srilanka_gnd_soil_aer_mapping.csv
• Point-in-polygon spatial lookup              • SQLite offline relational database
• DOA crop category lists per AER              • FAO/DOA physiological limit matrix
```

### 2.1 NRMC Agro-Ecological Regions GIS Service
* **Source URL:** `https://nrmc.maps.arcgis.com/apps/mapviewer/index.html?webmap=604aa4e3ff0248b7b579d74141d56e5f`
* **Underlying REST Endpoint:** 
  `https://services-ap1.arcgis.com/xkNZ2b4HR7f8A3IH/arcgis/rest/services/AgroMap/FeatureServer/0`
* **Protocol & Format:** ESRI REST API $\rightarrow$ GeoJSON / JSON
* **Geometry:** WGS84 (EPSG:4326) MultiPolygon / Polygon
* **Feature Count:** Exactly 347 polygon features covering all 46 Agro-Ecological Regions across Sri Lanka.
* **Key Attributes Extracted:**
  * `ZONE` / `Agro_Ecolo`: AER Identifier (e.g., `DL1a`, `DL1b`, `IL1a`, `WM2a`, `WU1`, etc.)
  * `Soil_Type`: Soil association classification (e.g., *Reddish Brown Earths & Low Humic Gley Soils*, *Red-Yellow Podzolic*, *Noncalcic Brown*)
  * `Terrain`: Landscape classification (e.g., *Undulating*, *Rolling*, *Hilly*, *Flat*)
  * `RF__mm_`: 75% rainfall expectancy (e.g., `> 900 mm`, `1200 - 1500 mm`)
  * `Suitable_c`: DOA-approved cash crops and vegetables
  * `Suitable_1`: Major field crops and grains (Paddy, Cowpea, Green gram, Gingelly)
  * `Suitable_2` & `Suitable_3`: Secondary vegetables, yams, and pulses
  * `Suitable_F`: Fruit crops (Banana, Mango, Papaya, Orange, Cashew, Passion fruit)
  * `Other_Pera`: Perennial crops (Coconut, Palmyrah, Murunga)

### 2.2 Department of Agriculture Crop Suitability Portal
* **Source URL:** `https://cropsuitability.doa.gov.lk/map.html`
* **Underlying Architecture:**
  * Master map links to 25 district endpoints: `[District].php` (e.g., `Anuradhapura.php`, `Kurunegala.php`, `Kandy.php`).
  * Each district contains interactive JavaScript map areas representing **Agriculture Instructor (AI) Ranges** (962 total identified across the 25 districts).
  * Clicking an AI Range triggers a session cookie: `Cookie: name=<AI_Range_Name>` and dispatches to `https://cropsuitability.doa.gov.lk/action.php`.
  * `action.php` queries the backend database and outputs an HTML table containing every **Grama Niladhari Division (GND)** within that AI range.
* **Extracted Attributes:**
  * `P_AI`: Agriculture Instructor Range name
  * `GND`: Grama Niladhari Division name
  * `AGRO_ECO_R`: Specific AER link / code (e.g., `DL1b-Anuradhapura`)
  * `TERRAIN`: Local terrain
  * `MAJOR_SOIL`: Dominant soil series/association
  * `Annual_RF_mm`: Annual rainfall range in millimeters

### 2.3 FAO EcoCrop & National Agronomic Benchmarks
* **FAO EcoCrop:** `https://www.fao.org/land-water/resources/tools/databases/en`
  * Provides physiological survival limits ($pH_{min}, pH_{max}, EC_{max}$, waterlogging sensitivity).
* **SRICANSOL Soil Science Society Database:** `https://cat.nsf.gov.lk/cgi-bin/koha/opac-MARCdetail.pl?biblionumber=3023`
  * National Science Foundation monograph: *"Soils of the wet zone of Sri Lanka: morphology, characterization and classification"* (Prof. R.B. Mapa et al.).
  * Defines soil physical benchmarks: texture fractions (sand/silt/clay), bulk density, field capacity.
* **DOA Map Gallery & Crop Suitability Index:** `https://doa.gov.lk/crop-map/` and `https://doa.gov.lk/map-gallery/`
  * Cross-reference guides for Horticultural Crops R&D Institute (HORDI) and Field Crops R&D Institute (FCRDI).

---

## 3. Target File Schema & Directory Structure

All extracted and normalized datasets will reside in the repository under a modular `data/` structure:

```
data/
├── spatial/
│   ├── nrmc_aer_boundaries.geojson        # 347 WGS84 polygons with AER attributes & suitable crops
│   └── aer_summary.json                   # Consolidated metadata per 46 AER zones
├── administrative/
│   ├── srilanka_gnd_soil_aer_mapping.csv  # 14,000+ GNDs mapped to AER, soil, terrain, rainfall
│   └── srilanka_agri_admin_lookup.sqlite  # Indexed SQLite DB for ultra-fast local edge queries
├── physiological/
│   ├── crop_physiological_limits.json    # FAO + DOA hard thresholds (pH, EC, drainage)
│   └── crop_dictionary.json               # Canonical English, Sinhala, and Tamil crop taxonomy
└── scrapers/
    ├── extract_nrmc_aer_geojson.py        # Automated ArcGIS REST extractor
    ├── scrape_doa_cropsuitability.py      # Concurrent 25-district & 962 AI Range scraper
    └── build_stage1_database.py           # Normalization & SQLite compiler
```

### 3.1 `nrmc_aer_boundaries.geojson` Schema
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "MultiPolygon",
        "coordinates": [...]
      },
      "properties": {
        "zone_code": "DL1b",
        "zone_name": "Dry Zone Low Country 1b",
        "soil_type": "Reddish Brown Earths & Low Humic Gley Soils",
        "terrain": "Undulating",
        "rainfall_expectancy_mm": ">900",
        "erosion_class": "Moderate",
        "suitable_cash_crops": ["Chilli", "Big Onion", "Tomato", "Capsicum", "Brinjal", "Okra"],
        "suitable_field_crops": ["Rice", "Maize", "Green gram", "Cowpea", "Black gram", "Gingelly"],
        "suitable_fruits": ["Banana", "Papaya", "Mango", "Lime", "Guava"],
        "suitable_perennials": ["Coconut", "Cashew", "Murunga"]
      }
    }
  ]
}
```

### 3.2 `srilanka_gnd_soil_aer_mapping.csv` Schema
| Column Name | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `district` | VARCHAR | Anuradhapura | Administrative District |
| `ai_range` | VARCHAR | Mihintale | Agriculture Instructor Range |
| `gnd_name` | VARCHAR | Bogahayaya | Grama Niladhari Division |
| `aer_code` | VARCHAR | DL1b | Assigned Agro-Ecological Region |
| `terrain` | VARCHAR | Undulating | Topographical terrain type |
| `major_soil` | VARCHAR | Reddish Brown Earth & Low Humic Gley | Dominant soil association |
| `annual_rf_mm` | VARCHAR | >900 | 75% rainfall expectancy limit |

### 3.3 `crop_physiological_limits.json` Schema
```json
{
  "crop_id": "chili",
  "name_en": "Chili / Capsicum",
  "name_si": "මිරිස්",
  "name_ta": "மிளகாய்",
  "category": "Cash Crop",
  "ph_min": 6.0,
  "ph_max": 6.8,
  "ph_opt_min": 6.2,
  "ph_opt_max": 6.5,
  "ec_max_ds_m": 1.2,
  "drainage_tolerance": "well_drained",
  "waterlogging_tolerance": false,
  "preferred_soil_textures": ["sandy_loam", "loam"],
  "source_standard": "DOA HORDI / FAO EcoCrop"
}
```

---

## 4. Extraction Execution Pipeline

### Phase 1: ArcGIS Spatial Boundary Extraction (`extract_nrmc_aer_geojson.py`)
1. **Query API:** Submit an automated query to:
   `https://services-ap1.arcgis.com/xkNZ2b4HR7f8A3IH/arcgis/rest/services/AgroMap/FeatureServer/0/query`
2. **Parameters:**
   - `where=1=1`
   - `outFields=*`
   - `f=geojson`
   - `outSR=4326` (WGS84 Lat/Lon coordinate projection)
3. **Attribute Clean-Up:**
   - Parse raw string attributes (`Suitable_c`, `Suitable_1`, `Suitable_2`, `Suitable_3`, `Suitable_F`, `Other_Pera`).
   - Clean whitespace, line breaks, and punctuation.
   - Save directly to `data/spatial/nrmc_aer_boundaries.geojson`.

### Phase 2: Concurrent DOA Portal Ingestion (`scrape_doa_cropsuitability.py`)
1. **District Enumeration:**
   - Parse `https://cropsuitability.doa.gov.lk/map.html` to obtain all 25 district filenames (`[District].php`).
2. **AI Range Extraction:**
   - Fetch each district page and extract active JavaScript triggers matching `user_name = "..."` or `openAction("...")`.
   - Total detected: 962 AI ranges.
3. **Multithreaded Data Retrieval:**
   - Use a thread pool (`concurrent.futures.ThreadPoolExecutor`, max 8 workers) with randomized micro-delays (100–200 ms) to avoid overloading the server.
   - Send requests to `action.php` with headers: `{'Cookie': 'name=<AI_Range>'}`.
   - Parse table columns: `[P_AI, GND, AGRO_ECO_R, TERRAIN, MAJOR_SOIL, Annual_RF_mm]`.
4. **Export:**
   - Write consolidated records to `data/administrative/srilanka_gnd_soil_aer_mapping.csv`.

### Phase 3: Taxonomy Normalization & Dictionary Matching
1. **Crop Entity Disambiguation:**
   - Raw records contain human typos (e.g., `Beat` $\rightarrow$ `Beet`, `Avacado`/`Avecardo` $\rightarrow$ `Avocado`, `Cauli flower` $\rightarrow$ `Cauliflower`, `Reddish` $\rightarrow$ `Radish`).
   - Run a fuzzy-match canonicalization script to map all 177 raw entries down to ~60 standardized crop entities.
2. **Multilingual Taxonomy Mapping:**
   - Enrich standardized crops with official Sinhala and Tamil names (vital for the farmer UX requirement in Section 5 of the architecture document).

### Phase 4: FAO EcoCrop & DOA Physiological Threshold Matrix
1. **Compile Hard Constraints:**
   - Cross-reference standard crops against FAO EcoCrop bounds and DOA HORDI / RRDI varietal guidelines.
   - Populate $[pH_{min}, pH_{max}]$, $EC_{max}$, drainage tolerance, and soil texture preferences.
2. **Validation Rules Formulation:**
   - Implement Boolean rejection logic:
     $$\text{Reject} \iff \left(pH_{measured} < pH_{min}\right) \lor \left(pH_{measured} > pH_{max}\right)$$
     $$\text{Reject} \iff \left(EC_{measured} > EC_{max}\right)$$
     $$\text{Reject} \iff \left(\text{drainage} == \text{"poorly\_drained"}\right) \land \left(\text{crop\_type} \neq \text{"lowland\_paddy"}\right)$$

### Phase 5: SQLite Database & Edge Deployment Packaging (`build_stage1_database.py`)
1. Create `srilanka_agri_admin_lookup.sqlite` with indexed tables:
   - `gnd_lookup(district, ai_range, gnd_name, aer_code, terrain, soil, rainfall)`
   - `aer_metadata(aer_code, zone_name, terrain, soil, rainfall, cash_crops, field_crops, fruit_crops)`
   - `crop_physiological_limits(crop_id, name_en, name_si, name_ta, ph_min, ph_max, ec_max, drainage)`
2. Package with an offline point-in-polygon helper class (`SpatialAERResolver`) using `shapely` / lightweight GeoJSON bounding box ray-casting for mobile and edge Python/Dart inference.

---

## 5. Risk Assessment & Mitigation

| Potential Risk | Severity | Probability | Mitigation Strategy |
| :--- | :---: | :---: | :---: |
| **DOA Server Rate Limiting / 503 Outage** | Medium | Low | Use thread pool limited to 6–8 workers with exponential backoff and persistent retry caching. |
| **Incomplete GND names in some AI ranges** | Low | Medium | Merge with the official Department of Census & Statistics (DCS) administrative boundary list. |
| **Polygon Complexity in WGS84 GeoJSON** | Low | Low | 347 features is lightweight (~3.5 MB). We can also generate a simplified GeoJSON (`tolerance=0.0001`) for faster mobile edge execution. |
| **Spelling Variances in Crop Names** | Medium | High | Apply automated string normalization and canonical dictionary mapping in Phase 3. |

---

## 6. Verification & Quality Acceptance Criteria

1. **Spatial Coverage:** 100% of Sri Lankan landmass maps to at least one of the 46 AER polygons; point-in-polygon tests on representative coordinates (e.g., Anuradhapura `[8.31, 80.41]`, Kandy `[7.29, 80.63]`, Jaffna `[9.66, 80.01]`, Colombo `[6.92, 79.86]`) return correct AER codes (`DL1b`, `WM2b`, `DL3`, `WL1a`).
2. **Administrative Coverage:** At least 14,000 GND records successfully extracted and indexed in the SQLite table.
3. **Zero Data Loss:** All suitable crop lists from DOA are preserved in structured JSON arrays for each zone.
4. **Deterministic Hard-Filter Execution:** Given test probe inputs (e.g., $pH=4.8, EC=2.3$), the physiological gate correctly suppresses sensitive upland crops (e.g., Chili, Onion) and triggers remediation alerts.
