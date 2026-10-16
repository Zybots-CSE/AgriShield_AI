# Phase 1 — Step 2: Exploratory Data Analysis (EDA) Report
## Machine Learning Scoring Engine, Agronomic Matching & National Soil Fertility Benchmarks

---

## 1. Executive Summary & Architectural Purpose

In the **AgriTech Smart Soil Telemetry & Decision Support System**, Phase 1 (Pre-Planting Crop Selection) operates as a three-stage sequential decision pipeline. Following **Step 1 (Deterministic Spatial & Physiological Filters)**, which eliminates climatically unviable crops based on Agro-Ecological Region (AER) boundaries and absolute survival bounds ($pH, EC$, drainage), **Step 2** implements the **Machine Learning Scoring Engine & Nutrient Proximity Matching**:

```
[ Raw Hardware Probe Telemetry: pH, EC, Moisture, N, P, K, Temp, Humidity, Rain ]
                                         │
                                         ▼
                 ┌───────────────────────────────────────────────┐
                 │ Stage 1: Spatial & Physiological Filters      │
                 └───────────────────────┬───────────────────────┘
                                         │  (Surviving Candidate Crops)
                                         ▼
                 ┌───────────────────────────────────────────────┐
                 │ Stage 2: Machine Learning Scoring Engine      │  <--- [ THIS STAGE ]
                 │ • Probabilistic Telemetry Proximity (RF)      │
                 │ • Agronomic Target Vector Matching            │
                 │ • Soil Health Interlocks (pH & EC Hazards)    │
                 │ • Staged Nutrient Split Prescriptions         │
                 └───────────────────────┬───────────────────────┘
                                         │  (Top Ranked Crops with Compatibility %)
                                         ▼
                 ┌───────────────────────────────────────────────┐
                 │ Stage 3: Economic Viability Prioritization    │
                 │ • DCS Seasonal Yields & Farmgate Prices       │
                 └───────────────────────────────────────────────┘
```

Furthermore, Step 2 establishes the empirical scientific baseline for **Track 2 (In-Season Crop Health & Nutrient Management)** by providing staged phenological split application schedules (Basal, Top Dressing 1, Top Dressing 2, Panicle Initiation, Heading) and portable telemetry probe calibration brackets.

---

## 2. Step 2 Dataset Inventory

All datasets and generator modules are completely self-contained within `Data/Phase 1/Step 2/`:

| Dataset Identifier | File Path | Format | Size | Records / Entities | Primary Managing Entity / Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Kaggle Precision Ag Dataset** | `kaggle/Crop_recommendation.csv` | CSV | ~150 KB | 2,200 continuous rows | Kaggle Precision Agriculture Benchmark |
| **ML Training Space** | `ml_training/crop_recommendation_kaggle.csv` | CSV | ~150 KB | 2,200 continuous rows | Ingested Multi-Class Feature Space |
| **Sri Lankan Crop Benchmarks** | `ml_training/srilankan_crop_nutrient_benchmarks.csv` | CSV | ~1.66 KB | 21 Cultivars | DOA / RRDI / HORDI Extension Guidelines |
| **National Soil Survey Grid** | `national_soil_survey/srilanka_soil_fertility_2856_points.csv` | CSV | ~860 KB | 2,856 georeferenced points | DOA National Paddy Soil Fertility Survey (2023) |
| **District Fertility Baselines** | `national_soil_survey/district_soil_fertility_baselines.json` | JSON | ~110 KB | 25 Administrative Districts | DOA Soil Science Division / ArcGIS Layers |
| **Soil Critical Deficiency Limits**| `national_soil_survey/soil_critical_deficiency_limits.json` | JSON | ~2.0 KB | 6 Core Chemistry Parameters | DOA & Soil Science Society of Sri Lanka |
| **RRDI Rice Fertilizer Schedules** | `agronomic_schedules/rrdi_rice_fertilizer_schedules.json` | JSON | ~21.8 KB | 12 Varietal Schedules | Rice Research & Development Institute (Batalagoda) |
| **HORDI Vegetable Matrices** | `agronomic_schedules/hordi_vegetable_nutrient_matrices.json` | JSON | ~9.2 KB | 6 Cash Crops + Probe Brackets | Horticultural Crops Research Institute (Gannoruwa) |
| **DOA & Extension Literature** | `agronomic_schedules/raw_pdfs/` & `national_soil_survey/literature_pdfs/` | PDF | ~15.4 MB | 10 Official Extension Manuals | Department of Agriculture Sri Lanka |

---

## 3. Data Quality, Hygiene & Schema Audits

### 3.1 Kaggle Multi-Class Dataset Hygiene
- **Total Records:** 2,200 rows $\times$ 8 columns.
- **Completeness:** $100\%$ across all columns (`N`, `P`, `K`, `temperature`, `humidity`, `ph`, `rainfall`, `label`). Exactly **0 missing values**.
- **Class Balance:** Perfectly uniform distribution across **22 crop classes** with exactly $100$ observations per class ($4.545\%$ each).
- **Attribute Ranges:**
  * Nitrogen ($N$): Min $= 0.0$, Mean $= 50.55$, Max $= 140.0\text{ kg/ha ratio}$
  * Phosphorus ($P$): Min $= 5.0$, Mean $= 53.36$, Max $= 145.0\text{ kg/ha ratio}$
  * Potassium ($K$): Min $= 5.0$, Mean $= 48.15$, Max $= 205.0\text{ kg/ha ratio}$
  * Soil Reaction ($pH$): Min $= 3.50$, Mean $= 6.47$, Max $= 9.94$
  * Rainfall: Min $= 20.21\text{ mm}$, Mean $= 103.46\text{ mm}$, Max $= 298.56\text{ mm}$

### 3.2 National Soil Survey Grid Hygiene
- **Total Georeferenced Points:** 2,856 laboratory-analyzed sampling locations.
- **District Coverage:** All **25 administrative districts** represented (Ampara: 853 points, Anuradhapura: 549, Kurunegala: 239, Polonnaruwa: 198, etc.).
- **Missing Value Check:** 0 missing values across primary identifiers, coordinates (`wgs84_lon`, `wgs84_lat`), and chemical brackets (`ph_range`, `ec_range`, `olsen_p_ppm`, `exch_k_ppm`, `zn_ppm`, `mg_range`).
- **Data Hygiene Finding:** 11 survey points have unclassified whitespace (`' '`) for `climatic_zone` and `elevation_zone` (coastal boundary points), handled via automated fallback assignment (`UNCLASSIFIED / COASTAL` and `LOW COUNTRY`).

### 3.3 RRDI Rice Schedule Mathematical Balance Audit
- **Total Schedules Evaluated:** 12 varietal schedules (4 hydrological zones $\times$ 3 cultivar durations).
- **Total Split Applications:** 60 staged application rows.
- **Mathematical Balance Audit:** For every single schedule, the sum of split applications for Urea, TSP, MOP, and $\text{ZnSO}_4$ equals the stated total requirements with **$100\%$ mathematical precision** ($12/12$ schedules passed).

---

## 4. Deep Statistical & Visual Exploratory Analysis

### 4.1 Feature Correlations & Agronomic Clusters
- **Phosphorus ($P$) & Potassium ($K$) Strong Coupling ($r = 0.74$):** Heavy potassium and phosphorus feeders (e.g., apples, grapes, bananas) form a dense high-demand cluster distinct from field legumes.
- **Nitrogen ($N$) & Phosphorus ($P$) Moderate Inverse Relation ($r = -0.23$):** Leguminous crops (green gram, chickpea, cowpea) exhibit low $N$ requirement due to biological atmospheric nitrogen fixation ($Rhizobium$ symbiosis) but require moderate $P$ for nodulation and root elongation.
- **Near-Zero Linear Correlation of $pH$ ($|r| < 0.06$):** Demonstrates that soil reaction operates as an independent chemical survival gate rather than a collinear cofactor of mineral concentration.

### 4.2 Sri Lankan National Soil Reaction ($pH$) Crisis
Analysis of the 2,856 survey points reveals a major agronomic bottleneck in Sri Lankan soils:
- **$44.3\%$ of surveyed points** exhibit soil reaction below $pH\ 5.5$ ($1,264$ points in $pH\ 4-5$ and $3-4$ brackets).
- **Agronomic Impact:** Under strongly acidic conditions ($pH < 5.0$), aluminum ($Al^{3+}$) and iron ($Fe^{2+}$) toxicity becomes severe, and mineral phosphorus applied as TSP is rapidly chemisorbed into insoluble aluminum/iron phosphates.
- **Architectural Interlock:** The Stage 2 Scoring Engine strictly enforces an **Acidity Interlock Flag**: when $pH < 5.0$, the system issues a high-priority diagnostic prescription for $500 - 1000\text{ kg/ha}$ Agricultural Lime or Dolomite applied 2 weeks prior to fertilizer broadcasting.

### 4.3 Electrical Conductivity ($EC$) & Salinity Hazards
- Non-saline soils ($EC < 0.5\text{ dS/m}$): $2,185$ points ($76.5\%$).
- Slightly saline ($EC\ 0.5 - 1.0\text{ dS/m}$): $623$ points ($21.8\%$).
- Saline hazard ($EC > 2.0\text{ dS/m}$): $48$ coastal points ($1.7\%$).
- **Architectural Interlock:** When $EC > 2.0\text{ dS/m}$, chemical fertilizer recommendations are automatically suppressed to prevent osmotic root scorch. Farmers are instructed to flush fields and improve drainage trenches.

---

## 5. Machine Learning Model Architecture & Simulation

### 5.1 Classifier Training & Performance
- **Model:** Random Forest Classifier ($100$ estimators, `max_depth=12`, stratified $80/20$ train/test split).
- **Cross-Validated Accuracy:** **$99.09\%$** on unseen telemetry test vectors.
- **Telemetry Feature Importances:**
  1. Rainfall ($\text{mm}$): $23.4\%$
  2. Relative Humidity ($\%$): $21.8\%$
  3. Potassium ($K$): $17.5\%$
  4. Phosphorus ($P$): $16.1\%$
  5. Nitrogen ($N$): $12.3\%$
  6. Temperature ($^\circ\text{C}$): $5.7\%$
  7. Soil $pH$: $3.2\%$

### 5.2 Hybrid Scoring Formulation
To prevent black-box hallucinations and ground predictions in Sri Lankan agronomy, candidate crops from Stage 1 are ranked using a hybrid scoring function:

$$\text{Score}_{\text{Stage 2}} = 0.45 \cdot P_{\text{ML}}(\text{Crop} \mid \text{Telemetry}) + 0.55 \cdot S_{\text{agro}}$$

Where $S_{\text{agro}}$ represents the normalized inverse Euclidean proximity to calibrated Sri Lankan target vectors:

$$\Delta_{\text{chem}} = \sqrt{\left(\frac{|N - N_{\text{target}}|}{N_{\text{target}}}\right)^2 + \left(\frac{|P - P_{\text{target}}|}{P_{\text{target}}}\right)^2 + \left(\frac{|K - K_{\text{target}}|}{K_{\text{target}}}\right)^2 + \left(\frac{|pH - pH_{\text{opt}}|}{2.0}\right)^2}$$
$$S_{\text{agro}} = \frac{1}{1 + \Delta_{\text{chem}}}$$

### 5.3 Localized Commercial Fertilizer Formulation
Deficits are converted into standard commercial fertilizers procured by Sri Lankan farmers:
* **Urea ($46\%\text{ N}$):** $M_{\text{Urea}} = \left(\frac{\Delta N}{0.46}\right) \times \left(\frac{A}{2.471}\right)$
* **Triple Super Phosphate ($46\%\text{ P}_2\text{O}_5$):** $M_{\text{TSP}} = \left(\frac{\Delta P}{0.46}\right) \times \left(\frac{A}{2.471}\right)$
* **Muriate of Potash ($60\%\text{ K}_2\text{O}$):** $M_{\text{MOP}} = \left(\frac{\Delta K}{0.60}\right) \times \left(\frac{A}{2.471}\right)$

Where $A$ is the farmer's landholding in acres. Output quantities are reported in both kilograms and standard $50\text{ kg}$ sacks.

---

## 6. Simulation Scenario Results

| Scenario | Input Telemetry | Stage 1 Candidates | Top Ranked Crop | Compatibility | Commercial Prescriptions (Field Size) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A: Dry Zone Irrigated (Anuradhapura)** | $pH=5.8, EC=0.6, N=35, P=18, K=32$, Rain=$1100\text{ mm}$ | Rice, Maize, Chili, Banana, Cowpea | **Rice (Lowland Paddy - Irrigated Dry)** | **$88.4\%$** | Urea: $123.5\text{ kg}$ ($2.47$ sacks), TSP: $12.3\text{ kg}$, MOP: $5.4\text{ kg}$ ($2.0$ Acres) |
| **B: Up Country Highland (Nuwara Eliya)** | $pH=5.4, EC=0.8, N=50, P=55, K=75$, Temp=$16^\circ\text{C}$ | Potato, Cabbage, Tomato, Maize | **Potato (Highland Crop)** | **$89.2\%$** | Urea: $61.6\text{ kg}$ ($1.23$ sacks), TSP: $22.0\text{ kg}$, MOP: $30.4\text{ kg}$ ($1.0$ Acre) |
| **C: Coastal Acid-Saline Hazard (Ampara)** | $pH=4.4, EC=2.7\text{ dS/m}, N=20, P=5, K=25$ | Rice, Coconut | **Hazard Interlock Tripped** | **$0.0\%$** | Fertilizer suppressed. Remediation: $500-1000\text{ kg/ha}$ Dolomite + Freshwater field flushing |

---

## 7. Interactive Deliverable
All statistical procedures, plots, data hygiene checks, and simulation scenarios documented above are interactively runnable in:
- 📊 **Interactive Notebook:** [`step_2_exploratory_data_analysis.ipynb`](./step_2_exploratory_data_analysis.ipynb)
