# AgriTech Smart Soil Probe & Decision Support System
## Technical Blueprint: Datasets, Recommendation Engine & Crop Health Pipeline

---

## 1. Executive Summary

This document defines the architecture, data sources, and algorithmic design for an AgriTech handheld soil telemetry device and decision platform tailored for smallholder farmers in Sri Lanka. 

The system operates across two primary functional tracks:
1. **Pre-Planting Crop Selection:** Direct multi-factor evaluation using soil parameters ($pH$, $EC$, moisture, $NPK$), geographic context (Agro-Ecological Regions), and historical economic returns to identify the optimal crop.
2. **In-Season Crop Health & Nutrient Management:** Real-time diagnostics of nutrient deficits relative to growth stages, providing exact, actionable chemical fertilizer schedules (Urea, TSP, MOP, Zinc) expressed in localized units (kilograms, $50\text{ kg}$ sacks, acres, and perches).

---

## 2. Identified Sri Lankan Datasets & Agronomic Benchmarks

### 2.1 Government & National Research Portals (Sri Lanka)

| Dataset / Portal | Managing Entity | Key Parameters / Attributes | System Utility |
| :--- | :--- | :--- | :--- |
| **Soil Fertility Maps** (`doa.gov.lk/soil-fertility-map/`) | Department of Agriculture (DOA) | Soil $pH$, $EC$, available Phosphorus (Olsen $P$), exchangeable Potassium ($K$), $Mg$, $Zn$, $Cu$, heavy metals across all 25 administrative districts. | Establishes regional baseline chemistry, historical calibration offsets, and critical deficiency limits. |
| **Paddy Fertilizer Recommendation System** (`doa.gov.lk/fertilizer-recommendation/`) | Department of Agriculture (DOA) | Baseline $N, P, K, Zn$ matrices down to the **Grama Niladhari (GN) division** level for irrigated and rainfed conditions. | Lookup engine for field-level baseline targets for rice crops. |
| **RRDI Varietal Fertilizer Schedules** (`doa.gov.lk/rrdi_fertilizerrecomendation/`) | Rice Research & Development Institute (Batalagoda) | Stage-by-stage split application schedules (Basal, 1st Top Dressing, 2nd Top Dressing, Panicle Initiation) for 3-month, 3.5-month, and 4-month cultivars across Wet, Intermediate, and Dry zones. | Drives the temporal scheduling engine for paddy fertilization. |
| **HORDI Vegetable & Highland Crop Guidelines** (`doa.gov.lk/hordi-download-guidelines-2/`) | Horticultural Crops Research & Development Institute (Gannoruwa) | Recommended $NPK$ split rates, organic matter baselines, and micronutrient corrections for chili, tomato, big onion, potato, and cucurbits. | Provides target nutrient baselines and split applications for non-paddy cash crops. |
| **Agro-Ecological Regions (AER) & Suitability Maps** (`doa.gov.lk/crop-map/`) | Natural Resources Management Centre (NRMC) | 46 Agro-Ecological Zones classified by $75\%$ rainfall expectancy, elevation (Low/Mid/Up Country), and soil associations (e.g., Reddish Brown Earths, Noncalcic Brown, Red-Yellow Podzolic). | Hard-rule boundary filter mapping farmer GPS coordinates to viable climatic ranges. |
| **Agricultural Statistics & Farmgate Indices** (`statistics.gov.lk` / `data.gov.lk`) | Department of Census and Statistics (DCS) | Seasonal production data (Maha and Yala seasons from 1951 to present), district-level average yields ($\text{kg/ha}$), and monthly producer price indices. | Economic ranking module used to prioritize crops based on expected yield and market price. |
| **SRICANSOL Benchmark Soils Database** | Soil Science Society of Sri Lanka / Dept. of Agriculture | Physical and hydrological soil profiles: bulk density, particle size distribution (sand/silt/clay fractions), field capacity, and permanent wilting point. | Sensor calibration layer to adjust raw electrical conductivity and capacitance readings against soil texture. |

---

### 2.2 Global Agronomic Benchmarks & ML Training Sets

* **FAO EcoCrop Database (Food and Agriculture Organization):** Defines absolute physiological survival bounds and optimal ranges for soil $pH$, salinity ($EC$), drainage conditions, and root depth tolerance across tropical crops.
* **Precision Agriculture "Crop Recommendation Dataset" (Kaggle/Mendeley):** Tabular multi-class training data containing $2,200+$ records mapping continuous soil values ($N, P, K, pH$) and climate values (temperature, humidity, rainfall) to 22 crops.

---

## 3. Pre-Planting Pipeline: Crop Suitability Selection

To eliminate false-positive predictions from black-box ML models, the decision engine applies a three-stage sequential filter:

```
[GPS Coordinates] + [Raw Telemetry: pH, EC, Moisture, N, P, K]
                              │
                              ▼
        ┌───────────────────────────────────────────┐
        │ Stage 1: Spatial & Physiological Filters │
        └───────────────────────────────────────────┘
          • Map GPS to NRMC Agro-Ecological Region (AER)
          • Query FAO / DOA physiological limits:
              - Reject if measured pH is outside [pH_min, pH_max]
              - Reject if measured EC > EC_max
              - Reject upland crops if drainage is poorly drained
                              │
                              ▼
        ┌───────────────────────────────────────────┐
        │ Stage 2: Machine Learning Scoring Engine  │
        └───────────────────────────────────────────┘
          • Pass candidate crops to trained classifier (e.g., Random Forest)
          • Score proximity of soil NPK and climate telemetry to optimal vectors
          • Return top 3-5 candidates with compatibility percentages
                              │
                              ▼
        ┌───────────────────────────────────────────┐
        │ Stage 3: Economic Viability Prioritization│
        └───────────────────────────────────────────┘
          • Cross-reference DCS historical district yield data
          • Factor in Maha vs. Yala seasonal price trends
          • Output final ranked recommendations to farmer
```

### Sri Lankan Crop Suitability Soil Thresholds (Reference Rules)

| Crop | Permissible $pH$ Range | Salinity Limit ($EC$) | Preferred Soil Drainage & Texture |
| :--- | :--- | :--- | :--- |
| **Lowland Paddy (Rice)** | $5.5 - 6.5$ | $< 2.0\text{ dS/m}$ | Poorly drained, high clay/silt content (retains standing water) |
| **Chili / Capsicum** | $6.0 - 6.8$ | $< 1.2\text{ dS/m}$ | Well-drained sandy loam, friable structure (susceptible to root rot) |
| **Big Onion** | $6.5 - 7.5$ | $< 1.5\text{ dS/m}$ | Well-drained, light-to-medium loams with high base saturation |
| **Maize** | $5.8 - 7.0$ | $< 1.7\text{ dS/m}$ | Deep, well-drained loam or sandy clay loam |
| **Banana (Ambul/Kolikuttu)** | $6.0 - 7.5$ | $< 1.5\text{ dS/m}$ | Deep, organic-rich soil; highly intolerant to waterlogging |
| **Pineapple** | $4.5 - 5.5$ | Low | Coarse sandy loam, gravelly Ultisols, high acid tolerance |

---

## 4. In-Season Pipeline: Health Monitoring & Nutrient Scheduling

When a farmer has already established a crop, the device serves as an in-season soil health monitor.

### 4.1 Agronomic Formulation & Conversion Rules

Smallholder farmers in Sri Lanka procure commercial chemical fertilizers in $50\text{ kg}$ sacks or retail kilograms:
* **Urea:** $46\%\text{ N}$ ($1\text{ kg N} = \frac{1}{0.46} \approx 2.17\text{ kg Urea}$)
* **Triple Super Phosphate (TSP):** $46\%\text{ P}_2\text{O}_5$ ($1\text{ kg P}_2\text{O}_5 = \frac{1}{0.46} \approx 2.17\text{ kg TSP}$)
* **Muriate of Potash (MOP):** $60\%\text{ K}_2\text{O}$ ($1\text{ kg K}_2\text{O} = \frac{1}{0.60} \approx 1.67\text{ kg MOP}$)
* **Zinc Sulphate ($\text{ZnSO}_4 \cdot 7\text{H}_2\text{O}$):** $21\%\text{ Zn}$ ($1\text{ kg Zn} = \frac{1}{0.21} \approx 4.76\text{ kg ZnSO}_4$)

Land sizing units must be converted to standard Sri Lankan increments:
$$1\text{ hectare} = 2.471\text{ acres} = 395.36\text{ perches}$$

### 4.2 Deficit Calculation Equations

For a given crop, target growth stage, and geographic zone:
$$\Delta N = \max\left(0,\, Target_N - Measured_N\right)$$
$$\Delta P = \max\left(0,\, Target_P - Measured_P\right)$$
$$\Delta K = \max\left(0,\, Target_K - Measured_K\right)$$

Required commercial fertilizer mass $M$ (in kilograms) for a field size $A$ (in acres):
$$M_{\text{Urea}} = \left(\frac{\Delta N}{0.46}\right) \times \left(\frac{A}{2.471}\right)$$
$$M_{\text{TSP}} = \left(\frac{\Delta P}{0.46}\right) \times \left(\frac{A}{2.471}\right)$$
$$M_{\text{MOP}} = \left(\frac{\Delta K}{0.60}\right) \times \left(\frac{A}{2.471}\right)$$

### 4.3 Staged Split Application Logic

Nutrients are not applied simultaneously. The application timing matches the DOA/RRDI phenological calendar:

```
Growth Stage Timing (Paddy Example - 3.5 Month Variety):
┌──────────────────────────────┬───────────────────────────────┬───────────────────────────────┐
│ Basal (Land Preparation)     │ Top Dressing 1 (Week 2-3)     │ Top Dressing 2 / PI (Week 6-7)│
├──────────────────────────────┼───────────────────────────────┼───────────────────────────────┤
│ • 100% of Required TSP       │ • 50% of Required Urea        │ • Remaining 50% Urea          │
│ • 100% of Zinc Sulphate      │ • Water level: 2-3 cm         │ • 50% to 100% of Required MOP │
│ • 0% to 30% of Required MOP  │ • Do not broadcast in deep run│ • Grain filling and booting   │
└──────────────────────────────┴───────────────────────────────┴───────────────────────────────┘
```

### 4.4 Soil Health & Toxicity Interlock System

Before prescribing mineral fertilizer, the system evaluates secondary hazard thresholds:
1. **Soil Acidity ($pH < 5.0$):**
   * *Diagnostic:* High probability of aluminum ($Al^{3+}$) and iron ($Fe^{2+}$) toxicity; applied Phosphorus will be chemisorbed and unavailable.
   * *Corrective Action:* Prescribe agricultural lime or dolomite ($500 - 1000\text{ kg/ha}$) 2 weeks prior to fertilizer application.
2. **Elevated Salinity ($EC > 2.0\text{ dS/m}$):**
   * *Diagnostic:* High osmotic pressure preventing root water uptake; root scorch danger.
   * *Corrective Action:* Suppress chemical fertilizer suggestions; advise field flushing and standing water drainage.
3. **Moisture Extremes:**
   * *Diagnostic:* Severe saturation in non-paddy crops indicates waterlogging risks (damping-off/root rot). Advise raised bed cultivation or trench drainage before nutrient broadcasting.

---

## 5. Technical Implementation Blueprint

```
                      [ Handheld Hardware Probe ]
               (Soil pH, EC, Temp, Moisture, optical/ISE NPK)
                                   │
                             (BLE / WiFi)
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
        • TFLite / ONNX Classifier
                   │
                   ▼
       [ Farmer Advisory Interface ]
        • Sinhala / Tamil / English UI
        • Visual NPK Deficit Meters
        • Exact kg & 50 kg Bag Counts
        • Audio / Visual Split Schedules
```

---

## 6. Hackathon Presentation Strategy & Competitive Edge

* **Hyper-Localized Grounding:** Highlight the integration of DOA, RRDI, HORDI, and NRMC data over generic international datasets.
* **Farmer UX Alignment:** Deliver outputs using terms and units familiar to local farmers ($50\text{ kg}$ sacks, perches, acres, Maha/Yala seasons) rather than abstract scientific units ($\text{mg/kg}$, $\text{ppm}$).
* **Balanced Engineering Approach:** Emphasize the hybrid model architecture (strict agronomic boundary checks coupled with machine learning scoring) to prevent unfeasible crop recommendations.