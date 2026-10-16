# Phase 2: Exploratory Data Analysis (EDA) Report
## National Agronomic Portals, 12,907 Grama Niladhari Spatial Hierarchy, Audited Phenological Split Schedules & Soil Telemetry Calibration

---

## 1. Executive Summary & Architectural Role

In the **AgriTech Smart Soil Telemetry & Decision Support System**, Phase 2 establishes the empirical, legal, and agronomic foundation for **Track 2 (In-Season Crop Health & Nutrient Management)** while completing the spatial grounding for **Track 1 (Pre-Planting Crop Selection)**, as specified in [`1. agritech_hackathon_system_architecture.md`](../../1.%20agritech_hackathon_system_architecture.md).

```
                      [ Handheld Hardware Probe ]
               (Soil pH, EC, Temp, Moisture, optical/ISE NPK)
                                   │
                                   ▼
                      [ Mobile Edge Application ]
                     (Captures GPS + Telemetry)
                                   │
                   ┌───────────────┴───────────────┐
                   ▼                               ▼
       [ Offline Inference Engine ]     [ Cloud Sync & Analytics ]
        • SQLite Local DB:               • DCS Historical Statistics
          - NRMC 46 AER GeoJSON          • Global Market Indices
          - DOA GN Fertilizer Tables     • Model Re-training Hub
          - FAO Crop Parameter Bounds
        • Rule Filtering Engine
        • Soil Health Interlocks
        • Telemetry Calibration Layer
                   │
                   ▼
       [ Farmer Advisory Interface ]
        • Sinhala / Tamil / English UI
        • Visual NPK Deficit Meters
        • Exact kg & 50 kg Bag Counts
        • Audio / Visual Split Schedules
```

### 1.1 The Operational Distinction: Track 1 vs. Track 2
* **Track 1 (Pre-Planting Selection):** Answers *"What crop should I plant on this uncultivated parcel?"* using deterministic boundary filters ($pH, EC$, drainage), Random Forest ML scoring, and Department of Census and Statistics (DCS) Maha/Yala economic return ranking.
* **Track 2 (In-Season Nutrient Management):** Answers *"My crop is at Week 4 of vegetative growth. Exactly how many kilograms of Urea and MOP must I apply to my 60-perch field today?"* It evaluates real-time deficits against official Department of Agriculture (DOA) split schedules, protects against crop burn via Soil Health Interlocks ($pH < 5.0, EC > 2.0\text{ dS/m}$), and dynamically scales doses based on continuous telemetry probe readings.

### 1.2 Agronomic Formulations & Sri Lankan Land Sizing
Active nutrient deficits are converted to standard commercial chemical fertilizers procured by Sri Lankan farmers:
$$\Delta N = \max\left(0,\, Target_N - Measured_N\right)$$
$$\Delta P = \max\left(0,\, Target_P - Measured_P\right)$$
$$\Delta K = \max\left(0,\, Target_K - Measured_K\right)$$

Required commercial fertilizer mass $M$ (in kilograms) for field size $A$ (in acres):
$$M_{\text{Urea}} = \left(\frac{\Delta N}{0.46}\right) \times \left(\frac{A}{2.47105}\right)$$
$$M_{\text{TSP}} = \left(\frac{\Delta P}{0.46}\right) \times \left(\frac{A}{2.47105}\right)$$
$$M_{\text{MOP}} = \left(\frac{\Delta K}{0.60}\right) \times \left(\frac{A}{2.47105}\right)$$
$$M_{\text{ZnSO}_4} = \left(\frac{\Delta Zn}{0.21}\right) \times \left(\frac{A}{2.47105}\right)$$

Where:
$$1\text{ hectare} = 2.47105\text{ acres} = 395.368\text{ perches} \quad (1\text{ acre} = 160\text{ perches})$$

---

## 2. Phase 2 Dataset Inventory & Provenance Register

All Phase 2 assets are organized within `Data/Phase 2/datasets/`:

| Dataset Identifier | File Path | Format | Records / Extent | Primary Managing Entity / Source | System Utility |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Grama Niladhari Administrative Hierarchy** | `datasets/gn/draft/gn_records.csv` | CSV / JSON | 12,907 divisions | DOA / NRMC CSR for GND Portal | Ground-truth spatial resolution mapping GPS/district/DSD to GN & AER |
| **Audited Crop Fertilizer Split Recommendations** | `datasets/draft/sri_lanka_fertilizer_recommendation_dataset.csv` | CSV / JSON | 103 split stages | RRDI, HORDI, FRDI, FCRDI | Stage-by-stage split application schedules (Basal, Top Dressing 1, 2, PI) |
| **Fertilizer Season Totals Benchmark** | `datasets/draft/sri_lanka_fertilizer_season_totals.csv` | CSV | 26 packages | DOA National Commodity Research Institutes | Audit baseline for seasonal total nutrient quotas and reconciliation |
| **District Soil Fertility Baseline Parameters** | `datasets/soil_fertility/sri_lanka_soil_fertility_parameters.csv` | CSV | 25 districts | DOA Soil Fertility Survey (2,856 points) | Regional baseline mode $pH$, acidity %, salinity hazard %, and P/K deficiency % |
| **Soil Health & Toxicity Interlocks** | `datasets/soil_fertility/soil_health_interlock_rules.json` | JSON | 5 Safety Gates | DOA & Soil Science Society Guidelines | Fail-safe gates ($pH < 5.0$ lime interlock, $EC > 2.0\text{ dS/m}$ flushing, moisture) |
| **Soil Critical Deficiency Limits** | `datasets/soil_fertility/soil_critical_deficiency_limits.json` | JSON | 6 Parameters | DOA Soil Science Division | Official critical limits ($P < 10\text{ ppm}$, $K < 60\text{ ppm}$, $Zn < 1\text{ ppm}$) |
| **Telemetry Probe / Kit Calibration** | `datasets/soil_fertility/soil_test_kit_calibration.json` | JSON | Multipliers | DOA Extension Services | Dynamic telemetry multipliers ($-40\%$ to $+25\%$) based on continuous P & K |
| **SRICANSOL Soil Physics Profiles** | `datasets/soil_physics/sricansol_soil_texture_benchmarks.json` | JSON | 7 Soil Groups | Soil Science Society of Sri Lanka | Texture benchmarks (sand/silt/clay), bulk density, FC, PWP, and sensor offsets |

---

## 3. Data Quality, Hygiene & Schema Audits

### 3.1 Grama Niladhari (GN) Portal Dataset Hygiene
* **Total Administrative Records:** Exactly **12,907 Grama Niladhari divisions** cataloged.
* **National Spatial Coverage:** All **25 administrative districts** fully represented ($100\%$ national completeness).
* **Divisional Secretariat Divisions (DSDs):** 314 distinct DSDs.
* **Agrarian Service Centres (ASCs):** 529 distinct ASCs.
* **Agro-Ecological Region Mapping:** 44 distinct Agro-Ecological Regions (AERs) directly resolved down to the individual GN division.
* **Data Cleansing:** The original JSON `cells` payload embedded in each row was extracted and structured into standardized schema fields (`district`, `dsd_name`, `asc_name`, `asc_code`, `asc_extent_km2`, `aer_code`, `gn_name`, `gn_code`), stripping non-breaking whitespace and encoding anomalies.

### 3.2 Audited Crop Fertilizer Recommendation Dataset
* **Total Staged Application Records:** 103 split application rows across 26 audited packages.
* **Commodity Representation (13 Crops):**
  - **Paddy (Rice):** 55 split stages across 11 packages (Wet Zone vs. Intermediate/Dry Zone; Irrigated vs. Rainfed; 3-Month, 3.5-Month, 4-Month varieties).
  - **Vegetable & Highland Cash Crops:** Potato (11 stages), Tomato (6 stages), Cabbage (3 stages), Brinjal (3 stages), Capsicum (3 stages), Beetroot (2 stages), Cassava (3 stages), Big Onion (3 stages), Cucurbits (3 stages), Hybrid Maize (3 stages), Banana (4 stages), and Pineapple (4 stages).
* **Zero vs. Null Semantic Integrity:**
  - Blank or dash cells in official DOA tables are strictly distinguished from explicit numeric zero.
  - Urea is applied across 90 split events.
  - TSP is concentrated in 26 stages ($100\%$ Basal land preparation).
  - MOP is distributed across 64 stages (Basal + vegetative tillering + heading).
  - Zinc Sulphate is applied in 11 basal stages (exclusively for rice in target zones).

### 3.3 100% Mathematical Reconciliation Audit
Every split application stage was aggregated by `package_id` and verified against the published seasonal totals in `sri_lanka_fertilizer_season_totals.csv`:
$$\Delta = \left| \sum_{\text{stages}} M_{\text{stage}} - M_{\text{Season Total}} \right|$$
* **Max Absolute Discrepancy:** Exactly **$0.0000\text{ kg/ha}$** across all 26 packages.
* **Audit Result:** **$100\%$ MATHEMATICAL RECONCILIATION VERIFIED**.

### 3.4 Agronomic Edge-Case Reconciliation
1. **Wet Zone Irrigated 3.5-Month Rice Zinc Allocation:** Resolved to 5.0 kg/ha Basal application per RRDI agronomic bulletins.
2. **Badulla District Tomato High-Phosphorus Exception:** Codified into package `hordi_tomato-badulla-high-p-package`. Standard HORDI tomato prescribes 435 kg/ha TSP ($200\text{ kg } P_2O_5$); however, decades of continuous vegetable fertilization in Badulla soils have caused dangerous phosphorus accumulation ($> 30\text{ ppm}$ Olsen P). The audited Badulla package slashes TSP by $\approx 50\%$ to 215 kg/ha ($98.9\text{ kg } P_2O_5$), protecting farmers against fertilizer expenditure and preventing environmental eutrophication.

---

## 4. Deep Statistical & Visual Exploratory Analysis

### 4.1 Island-wide Administrative & Agro-Ecological Hierarchy
* **GN Density per District:** Kurunegala holds the highest GN density ($1,525$ divisions, $11.8\%$), followed by Gampaha ($1,097$), Kandy ($1,042$), Galle ($876$), and Kalutara ($733$). The lowest densities occur in northern and eastern districts (Vavuniya: $91$, Kilinochchi: $95$, Monaragala: $131$, Mullaitivu: $133$, Mannar: $149$).
* **Dominant Agro-Ecological Regions:**
  - **WL3 (Wet Low Country 3):** $1,476$ GNs ($11.4\%$)
  - **IL1a (Intermediate Low Country 1a):** $1,240$ GNs ($9.6\%$)
  - **WL2a (Wet Low Country 2a):** $1,199$ GNs ($9.3\%$)
  - **DL1b (Dry Low Country 1b):** $1,014$ GNs ($7.9\%$)
  - **WL1a (Wet Low Country 1a):** $1,006$ GNs ($7.8\%$)
* **Macro Agro-Climatic Zone Distribution:**
  - **Wet Zone (WZ):** $5,892$ divisions ($45.65\%$)
  - **Intermediate Zone (IZ):** $3,618$ divisions ($28.03\%$)
  - **Dry Zone (DZ):** $3,397$ divisions ($26.32\%$)

### 4.2 Phenological Split Application Timing Logic
* **Basal Incorporation:** In all 13 crops, $100\%$ of recommended Triple Super Phosphate (TSP) is applied at basal land preparation. Because phosphorus forms insoluble chelates with soil minerals and moves less than $2\text{ mm}$ via diffusion, top-dressed TSP is completely inaccessible to root systems.
* **Vegetative Top Dressing (Weeks 2–4):** High-dose Urea ($50 - 75\text{ kg/ha}$) provides available nitrate/ammonium during active tillering in rice and leaf canopy development in vegetables.
* **Reproductive Top Dressing (Weeks 6–8):** Balanced Urea + Muriate of Potash (MOP) application drives panicle initiation, spikelet development, and fruit filling. Potassium regulates stomatal conductance and starch translocation.

### 4.3 Total Nutrient Demand Profiles Across Crops
* **Highest Nitrogen Consumers:** Cabbage ($138.0\text{ kg N/ha}$ via $300\text{ kg}$ Urea), Potato ($75.9\text{ kg N/ha}$ via $165\text{ kg}$ Urea), and Irrigated Dry Zone Rice ($126.5\text{ kg N/ha}$ via $275\text{ kg}$ Urea).
* **Highest Phosphate Consumers:** Standard Tomato ($200.1\text{ kg } P_2O_5\text{/ha}$ via $435\text{ kg}$ TSP), Potato ($124.2\text{ kg } P_2O_5\text{/ha}$ via $270\text{ kg}$ TSP), and Capsicum ($80.5\text{ kg } P_2O_5\text{/ha}$ via $175\text{ kg}$ TSP).
* **Highest Potash Consumers:** Banana ($180.0\text{ kg } K_2O\text{/ha}$ via $300\text{ kg}$ MOP), Potato ($90.0\text{ kg } K_2O\text{/ha}$ via $150\text{ kg}$ MOP), and Capsicum ($75.0\text{ kg } K_2O\text{/ha}$ via $125\text{ kg}$ MOP).

---

## 5. District Soil Fertility Baselines & Regional Chemical Hazards

Analysis of the 25 administrative districts across the 2,856 georeferenced survey points highlights two major chemical crises:

### 5.1 The National Soil Acidity Crisis ($pH < 5.5$)
* **Prevalence:** In Wet Zone districts, severe soil acidity dominates:
  - **Kalutara:** $92.4\%$ of survey points below $pH\ 5.5$ (Mode: strongly acidic $4.0 - 5.0$).
  - **Galle:** $89.1\%$ below $pH\ 5.5$.
  - **Ratnapura:** $84.3\%$ below $pH\ 5.5$.
  - **Colombo & Gampaha:** $> 78\%$ below $pH\ 5.5$.
* **Agronomic Hazard:** Under strongly acidic conditions ($pH < 5.0$), exchangeable aluminum ($Al^{3+}$) and iron ($Fe^{2+}$) become toxic. Broadcasting water-soluble TSP into strongly acidic soil results in instantaneous chemisorption into insoluble variscite ($AlPO_4 \cdot 2H_2O$) and strengite ($FePO_4 \cdot 2H_2O$), rendering fertilizer completely useless to the plant.
* **Prescription Interlock:** When probe telemetry detects $pH < 5.0$, `GATE_PH_ACIDITY_HAZARD` is tripped. Immediate TSP broadcast is suppressed, and the farmer is prescribed $500 - 1000\text{ kg/ha}$ ($200 - 400\text{ kg/acre}$) Agricultural Lime or Dolomite ($CaCO_3 \cdot MgCO_3$) incorporated 2 weeks prior.

### 5.2 The Coastal & Dry Zone Salinity Crisis ($EC > 2.0\text{ dS/m}$)
* **Prevalence:** Secondary salinization is concentrated in arid and coastal tracts:
  - **Jaffna:** $6.8\%$ of points exceed the critical saline hazard limit ($EC > 2.0\text{ dS/m}$).
  - **Mannar:** $5.2\%$ hazard prevalence.
  - **Batticaloa & Hambantota:** $3.5 - 4.1\%$ hazard prevalence.
* **Agronomic Hazard:** Elevated electrical conductivity creates severe osmotic stress ($\Psi_s < -0.2\text{ MPa}$), exceeding root suction pressure and causing plasmolysis, leaf necrosis, and crop failure.
* **Prescription Interlock:** When probe telemetry detects $EC > 2.0\text{ dS/m}$, `GATE_EC_SALINITY_HAZARD` is tripped. All mineral chemical fertilizer is withheld, and the system instructs the farmer to flush the field with standing clean water and clear perimeter drainage furrows.

---

## 6. Soil Health Interlocks & Telemetry Probe Calibration

### 6.1 Codified Safety Gates
The engine strictly enforces 5 safety gates (`soil_health_interlock_rules.json`):

```
                        [ Measured Hardware Telemetry ]
                                       │
           ┌───────────────────────────┼───────────────────────────┐
           ▼                           ▼                           ▼
    [ Soil pH < 5.0 ]           [ Soil EC > 2.0 ]          [ Moisture > 85% ]
           │                           │                     (Upland Crops)
           ▼                           ▼                           ▼
[ GATE_PH_ACIDITY_HAZARD ]   [ GATE_EC_SALINITY_HAZARD ]   [ GATE_MOISTURE_EXCESS ]
• Suppress Basal TSP         • Suppress ALL Fertilizer     • Halt Top Dressing
• Prescribe Lime / Dolomite  • Flush with Clean Water      • Excavate Furrows
  (500-1000 kg/ha, 2 wks)    • Drain Standing Water        • Construct Raised Beds
```

### 6.2 Dynamic Telemetry Calibration Multipliers
Rather than static table lookup, live probe readings for available Olsen Phosphorus and exchangeable Potassium dynamically scale the baseline fertilizer quotas (`soil_test_kit_calibration.json`):

| Nutrient Parameter | Measured Value (Probe Reading) | Agronomic Classification | Applied Dose Adjustment (%) | Advisory Text |
| :--- | :--- | :--- | :--- | :--- |
| **Available Phosphorus (Olsen P)** | $< 5.0\text{ ppm}$ | Very Low | **$+25\%$ TSP** | Severe deficiency; increase basal TSP by $25\%$. |
| | $5.0 - 10.0\text{ ppm}$ | Low (Critical Limit) | **$100\%$ TSP** | Apply standard recommended DOA baseline. |
| | $10.0 - 20.0\text{ ppm}$ | Medium (Optimal) | **$-25\%$ TSP** | Adequate reserves; reduce basal TSP by $25\%$. |
| | $> 20.0\text{ ppm}$ | High (Saturated) | **$0\%$ TSP (Omit)** | Soil reserves sufficient; omit basal TSP entirely. |
| **Exchangeable Potassium (Exch K)** | $< 60.0\text{ ppm}$ | Low (Critical Limit) | **$+25\%$ MOP** | Severe deficiency; increase total MOP by $25\%$. |
| | $60.0 - 120.0\text{ ppm}$ | Medium (Optimal) | **$100\%$ MOP** | Apply standard recommended DOA baseline. |
| | $> 120.0\text{ ppm}$ | High (Saturated) | **$-40\%$ MOP** | High exchangeable reserves; reduce total MOP by $40\%$. |

---

## 7. SRICANSOL Soil Physics & Hardware Sensor Calibration

The SRICANSOL benchmark monograph (*Soils of the Wet, Intermediate and Dry Zones of Sri Lanka*, Prof. R.B. Mapa et al.) provides physical profiles for Sri Lanka's 7 Great Soil Groups:

| Great Soil Group | Abbr. | Textural Class | Bulk Density ($\text{g/cm}^3$) | Sand % | Silt % | Clay % | Field Capacity (FC % vol) | Wilting Point (PWP % vol) | Available Water (AWC % vol) | Sensor Capacitance Offset |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Reddish Brown Earths** | RBE | Sandy Clay Loam | $1.52$ | $62.0\%$ | $10.0\%$ | $28.0\%$ | $22.0\%$ | $11.0\%$ | $11.0\%$ | $1.05$ |
| **Low Humic Gley Soils** | LHG | Clay / Heavy Loam | $1.40$ | $12.0\%$ | $26.0\%$ | $62.0\%$ | $34.0\%$ | $20.0\%$ | $14.0\%$ | $1.18$ |
| **Red-Yellow Podzolic** | RYP | Sandy Clay Loam | $1.35$ | $54.0\%$ | $16.0\%$ | $30.0\%$ | $26.0\%$ | $14.0\%$ | $12.0\%$ | $1.02$ |
| **Noncalcic Brown Soils** | NCB | Sandy Loam / Loam | $1.58$ | $74.0\%$ | $8.0\%$ | $18.0\%$ | $18.0\%$ | $7.0\%$ | $11.0\%$ | $0.98$ |
| **Calcic Latosols** | LAT | Sandy Clay Loam | $1.48$ | $68.0\%$ | $6.0\%$ | $26.0\%$ | $20.0\%$ | $9.0\%$ | $11.0\%$ | $1.04$ |
| **Sandy Regosols** | REG | Coarse Sand | $1.65$ | $92.0\%$ | $3.0\%$ | $5.0\%$ | $8.0\%$ | $3.0\%$ | $5.0\%$ | $0.88$ |
| **Alluvial Soils** | ALU | Silty Loam / Loam | $1.42$ | $42.0\%$ | $36.0\%$ | $22.0\%$ | $28.0\%$ | $13.0\%$ | $15.0\%$ | $1.08$ |

### Sensor Calibration Implications:
1. **Capacitive Moisture Sensor Calibration:** Bulk dielectric permittivity ($\varepsilon_b$) is strongly influenced by clay fraction due to bound water dipole relaxation. Probes deployed in Low Humic Gley soils ($62\%$ clay) require a $+18\%$ calibration offset, whereas probes in Sandy Regosols ($92\%$ sand) require a $-12\%$ offset.
2. **Irrigation Trigger Points:** In Sandy Regosols, Available Water Capacity is only $5.0\%$ volumetric moisture; irrigation must be triggered at $6.5\%$ moisture to avoid irreversible crop wilting. In Low Humic Gleys, AWC is $14.0\%$, buffering crops against short-term moisture deficits.

---

## 8. End-to-End Decision Support Simulation Results

The recommendation engine was evaluated across two realistic Sri Lankan smallholder farming scenarios:

### Scenario 1: Anuradhapura Lowland Paddy Smallholder
* **Location:** Anuradhapura District, Uhana GN (DL1b, Dry Zone), Irrigated Lowland.
* **Land Area:** $2.5\text{ Acres}$ ($400\text{ Perches} / 1.012\text{ ha}$).
* **Crop:** Rice (Lowland Paddy, 3.5-Month Cultivar, Irrigated).
* **Live Probe Telemetry:** $pH = 6.2$ (Optimal), $EC = 0.35\text{ dS/m}$ (Normal), Moisture $= 78\%$ (Saturated), Olsen $P = 7.2\text{ ppm}$ (Low -> $100\%$ TSP), Exch $K = 52.0\text{ ppm}$ (Low -> $+25\%$ MOP).
* **Engine Output:**
  - Status: **APPROVED** (All safety gates passed).
  - Commercial 50 kg Sacks Required: **5 Sacks Urea**, **2 Sacks TSP**, **2 Sacks MOP**.
  - Phenological Staged Calendar:
    1. *Basal (Land Prep):* $0.0\text{ kg}$ Urea, $55.7\text{ kg}$ TSP ($139.1\text{ g/perch}$), $0.0\text{ kg}$ MOP, $5.1\text{ kg } ZnSO_4$.
    2. *2 Weeks:* $50.6\text{ kg}$ Urea ($126.5\text{ g/perch}$).
    3. *4 Weeks:* $75.9\text{ kg}$ Urea ($189.7\text{ g/perch}$), $31.6\text{ kg}$ MOP ($79.0\text{ g/perch}$).
    4. *6 Weeks:* $65.8\text{ kg}$ Urea ($164.4\text{ g/perch}$), $44.3\text{ kg}$ MOP ($110.7\text{ g/perch}$).
    5. *8 Weeks (Heading):* $35.4\text{ kg}$ Urea ($88.5\text{ g/perch}$).

### Scenario 2: Badulla Vegetable Smallholder (Active Hazard Interlocks)
* **Location:** Badulla District, Welimada GN (IU3a, Intermediate High Country), Rainfed Highland.
* **Land Area:** $60\text{ Perches}$ ($0.375\text{ Acres} / 0.152\text{ ha}$).
* **Crop:** Tomato (Verified Badulla High-P Package).
* **Live Probe Telemetry:** $pH = 4.7$ (CRITICAL ACIDITY!), $EC = 0.40\text{ dS/m}$, Moisture $= 65\%$, Olsen $P = 34.0\text{ ppm}$ (Severe P Buildup!), Exch $K = 140.0\text{ ppm}$ (High K).
* **Engine Output:**
  - Status: **APPROVED WITH ACTIVE HAZARDS**.
  - Active Alert 1: `CRITICAL ACIDITY INTERLOCK (pH < 5.0)` — High aluminum/iron toxicity risk. Basal TSP suppressed until liming.
  - Soil Amendment Prescription: **$112.5\text{ kg}$ Agricultural Dolomite** broadcast and incorporated 2 weeks prior to planting.
  - Active Alert 2: `GATE_OLSEN_P_ADJUSTMENT` — Olsen P at $34.0\text{ ppm}$ exceeds $20\text{ ppm}$ threshold. Basal TSP dose reduced from $215\text{ kg/ha}$ to **$0.0\text{ kg/ha}$** (Saving the farmer $32.6\text{ kg}$ of unneeded TSP!).
  - Active Alert 3: `GATE_EXCH_K_ADJUSTMENT` — High soil K reduces total MOP dose by $40\%$.
  - Phenological Staged Calendar (Scaled for 60 Perches):
    1. *Basal:* $0.0\text{ kg}$ Urea, $0.0\text{ kg}$ TSP ($0.0\text{ g/perch}$), $7.3\text{ kg}$ MOP ($121.3\text{ g/perch}$).
    2. *4 Weeks:* $12.1\text{ kg}$ Urea ($202.3\text{ g/perch}$), $7.3\text{ kg}$ MOP ($121.3\text{ g/perch}$).
    3. *8 Weeks:* $12.1\text{ kg}$ Urea ($202.3\text{ g/perch}$), $7.3\text{ kg}$ MOP ($121.3\text{ g/perch}$).

---

## 9. Hackathon Competitive Edge & System Deliverables

| Hackathon Criterion | Conventional Approach | AgriShield Phase 2 Solution |
| :--- | :--- | :--- |
| **Spatial Grounding** | Generic nationwide average recommendations | **12,907 verified Grama Niladhari divisions** resolving directly to 44 Agro-Ecological Regions. |
| **Agronomic Integrity** | Black-box ML predicting random kg numbers | **Exact DOA/RRDI/HORDI split schedules** audited with $100\%$ mathematical balance ($\Delta = 0.0\text{ kg/ha}$). |
| **Crop Safety** | Applying chemical fertilizer regardless of soil state | **Codified Soil Health Interlocks** preventing toxic phosphorus fixation in acid soils ($pH < 5.0$) and root scorch in saline soils ($EC > 2.0\text{ dS/m}$). |
| **Farmer UX Alignment** | Abstract scientific units ($\text{ppm}, \text{mg/kg}, \text{kg/ha}$) | Localized Sri Lankan increments: **$50\text{ kg}$ commercial sacks**, **retail kg**, and **grams per perch**. |
| **Hardware Integration** | Uncalibrated capacitance sensors | Textural dielectric permittivity offsets from the **SRICANSOL monograph** for Sri Lanka's 7 Great Soil Groups. |
| **Edge Deployment** | Cloud-dependent API calls | Compact **SQLite edge database** ($< 25\text{ MB}$) for 100% offline inference on ESP32/mobile devices. |

---

## 10. Interactive Deliverable

All data processing pipelines, statistical calculations, high-resolution figures, interlock rule evaluations, and end-to-end simulations documented in this report are completely runnable in:
* 📊 **Executable Jupyter Notebook:** [`phase_2_exploratory_data_analysis.ipynb`](./phase_2_exploratory_data_analysis.ipynb)
