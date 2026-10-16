# In-Season Pipeline (Phase 2): Data Extraction & Ingestion Blueprint
## Real-Time Nutrient Deficits, Staged Split Application Schedules & Soil Health Interlocks

---

## 1. Executive Overview & Scope

According to the master system architecture outlined in [`1. agritech_hackathon_system_architecture.md`](./1.%20agritech_hackathon_system_architecture.md), **Track 2 (In-Season Crop Health & Nutrient Management)** and the pre-harvest guide [`Data/Phase 2/docs/Guide.md`](./Data/Phase%202/docs/Guide.md) govern the real-time operational diagnostics of the handheld soil probe.

When a farmer has already established a crop, the system transitions from crop suitability selection (Phase 1) to **in-season monitoring and chemical fertilizer prescription (Phase 2)**. The engine must:
1. **Diagnose Nutrient Deficits:** Compare real-time field telemetry ($N, P, K$, $pH$, $EC$, moisture) against DOA/RRDI/HORDI target baselines for the specific crop, variety lifespan, and phenological growth stage.
2. **Prescribe Localized Chemical Fertilizer Schedules:** Convert raw nutrient deficits ($\Delta N, \Delta P, \Delta K$) into commercial chemical fertilizers—Urea ($46\%\text{ N}$), Triple Super Phosphate (TSP, $46\%\text{ P}_2\text{O}_5$), Muriate of Potash (MOP, $60\%\text{ K}_2\text{O}$), and Zinc Sulphate ($\text{ZnSO}_4 \cdot 7\text{H}_2\text{O}, 21\%\text{ Zn}$)—scaled exactly to the farmer's landholding in localized units (acres, perches, kilograms, and $50\text{ kg}$ commercial sacks).
3. **Execute Phenological Split Applications:** Direct split fertilizer dosages according to official growth stage timelines (Basal, Top Dressing 1, Top Dressing 2, Panicle Initiation, Heading).
4. **Enforce Secondary Soil Health & Toxicity Interlocks:** Check absolute hazard limits ($pH < 5.0$ extreme acidity requiring agricultural lime/dolomite, $EC > 2.0\text{ dS/m}$ salinity triggering fertilizer suppression and field flushing, and saturation/waterlogging damping-off warnings).
5. **Calibrate Soil Texture & Hydrology:** Incorporate SRICANSOL physical soil profiles (bulk density, particle size distribution, field capacity, wilting point) to adjust raw capacitance and electrical conductivity sensor readings against soil texture.

This blueprint establishes the end-to-end plan to scrape, normalize, reconcile, and audit all datasets required to make Phase 2 completely operational and nationally representative.

---

## 2. Current State & Gap Analysis (Phase 2 Audit)

The repository currently contains an initial extraction pipeline under `Data/Phase 2/`:
* **RRDI Rice Fertilizer Schedules:** 11 packages and 55 stage records extracted across 4 hydrological conditions.
* **HORDI Vegetable Guides:** 7 crops scraped from single HTML pages (Tomato, Potato, Cabbage, Brinjal, Capsicum, Beetroot, Cassava), totaling 28 stage records.
* **GN Portal Crawler:** An initial crawler that executed 1 query on Ampara District (422 GN division rows).

### Critical Data Gaps in Phase 2

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                PHASE 2 SCRAPING DEFICIT AUDIT                                          │
├──────────────────────────────────────┬───────────────────────────────┬─────────────────────────────────┤
│ Target Component                     │ Current Scraped State         │ Required Complete State         │
├──────────────────────────────────────┼───────────────────────────────┼─────────────────────────────────┤
│ 1. GN-Level Paddy Fertilizer Portal  │ 1 District (Ampara, 422 rows) │ 25 Administrative Districts     │
│    (csrforgnd.doa.gov.lk)            │ in gn_records.csv             │ ~14,022 Grama Niladhari records │
├──────────────────────────────────────┼───────────────────────────────┼─────────────────────────────────┤
│ 2. Highland & Cash Crop Guidelines   │ 7 crops scraped               │ Include Big Onion, Cucurbits,   │
│    (HORDI / FCRDI / FRDI)            │ (No Big Onion, Cucurbits)     │ Maize, Banana, and Pineapple    │
├──────────────────────────────────────┼───────────────────────────────┼─────────────────────────────────┤
│ 3. Soil Fertility Baseline & Limits  │ Omitted in Phase 2            │ Integrate 2,856 points + 25     │
│    (doa.gov.lk/soil-fertility-map/)  │ (sri_lanka_soil_fertility_    │ district chemical distributions │
│                                      │  parameters.csv missing)      │ + toxicity interlock limits     │
├──────────────────────────────────────┼───────────────────────────────┼─────────────────────────────────┤
│ 4. SRICANSOL Soil Physics Database   │ Not Scraped                   │ Benchmark physical & hydrologic │
│    (SSSSL / NSF 3023)                │                               │ soil profiles for 7 soil groups │
├──────────────────────────────────────┼───────────────────────────────┼─────────────────────────────────┤
│ 5. Agronomic Edge Cases & Exceptions │ Flags logged in draft report  │ Structured rules for Badulla    │
│    (Prose notes, blank cells)        │ but not programmatic          │ tomato TSP & Wet Zone 3.5m Zn   │
└──────────────────────────────────────┴───────────────────────────────┴─────────────────────────────────┘
```

---

## 3. Data Source Inventory & Reverse-Engineered Architecture

```
                                  PUBLIC SRI LANKAN DATA SOURCES
                                                │
         ┌──────────────────────────────┬───────┴───────────────────────┬───────────────────────────────┐
         ▼                              ▼                               ▼                               ▼
[ csrforgnd.doa.gov.lk ]      [ DOA Research Portals ]     [ Soil Fertility Webmaps ]        [ SRICANSOL Monograph ]
• 25 District dropdowns        • RRDI (Rice Schedules)      • doa.gov.lk/soil-fertility-map/ • National Science Foundation
• 535 ASC dropdowns            • HORDI (Vegetables)         • 2,856 georeferenced points     • Bulk density & texture
• 14,022 GN division rows      • FCRDI (Onion, Maize, Grains• 17 chemical parameters         • Field capacity / Wilting
• Cropping calendars & ASCs    • FRDI (Banana, Pineapple)   • Island-wide deficiency limits  • Probe texture calibration
         │                              │                               │                               │
         └──────────────────────────────┼───────────────────────────────┴───────────────────────────────┘
                                        ▼
                     ┌───────────────────────────────────────────────┐
                     │          PHASE 2 EXTRACTION SUITE             │
                     │  • csr_gnd_portal_crawler.py (Expanded)       │
                     │  • fertilizer_scraping_and_extraction_suite.py│
                     │  • soil_fertility_parameter_extractor.py      │
                     │  • sricansol_soil_physics_compiler.py         │
                     └──────────────────────┬────────────────────────┘
                                            │
                                            ▼
                     ┌───────────────────────────────────────────────┐
                     │          NORMALIZED PHASE 2 DATASETS          │
                     │  • sri_lanka_fertilizer_recommendation.csv    │
                     │  • sri_lanka_gn_fertilizer_lookup.sqlite      │
                     │  • sri_lanka_soil_fertility_parameters.csv    │
                     │  • sricansol_soil_texture_benchmarks.json     │
                     │  • agronomic_interlock_rules.json             │
                     └───────────────────────────────────────────────┘
```

### 3.1 Source 1: NRMC CSR for GND Interactive Portal
* **URL:** `https://csrforgnd.doa.gov.lk/`
* **Underlying Architecture:**
  * Dropdown selectors: `#site1` (46 AERs), `#site2` (535 ASCs), `#site3` (25 Administrative Districts).
  * Direct query endpoint: `view_grama_niladhari_details.php?id=[District]&mark=3`
  * Table format: Trilingual table mapping District $\rightarrow$ DS Division $\rightarrow$ ASC $\rightarrow$ GN Division Name $\rightarrow$ GN Code $\rightarrow$ Dominant Soil Group $\rightarrow$ AER Code $\rightarrow$ Recommended Rice & Highland Crop Packages.
* **Extraction Strategy:**
  * Execute `csr_gnd_portal_crawler.py` with `--kind district --limit 25` to iterate through all 25 administrative districts.
  * Implement polite request pacing (minimum 1.5 seconds between requests), deterministic caching with SHA-256 hashes, and automatic retries.

### 3.2 Source 2: Department of Agriculture Research Institutes (HORDI, FCRDI, FRDI, RRDI)
* **Rice Research & Development Institute (RRDI, Bathalagoda):**
  * `https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_izdz/`
  * `https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_izdz/`
  * `https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_wz/`
  * `https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_wz/`
* **Horticultural Crops Research & Development Institute (HORDI, Gannoruwa):**
  * Tomato: `https://doa.gov.lk/hordi-crop-tomato/`
  * Potato: `https://doa.gov.lk/hordi-crop-potato/`
  * Cabbage: `https://doa.gov.lk/hordi-crop-cabbage/`
  * Brinjal: `https://doa.gov.lk/hordi-crop-brinjal/`
  * Capsicum: `https://doa.gov.lk/hordi-crop-capsicum/`
  * Beetroot: `https://doa.gov.lk/hordi-crop-beet-root/`
  * Cassava: `https://doa.gov.lk/hordi-crop-cassava/`
  * **Cucurbits (Cucumber / Bitter Gourd / Snake Gourd / Pumpkin):** `https://doa.gov.lk/hordi-download-guidelines-2/` and HORDI hybrid vegetable guides.
* **Field Crops Research & Development Institute (FCRDI, Mahailluppallama):**
  * **Big Onion (*Allium cepa*):** Recommended basal and top dressing splits (Basal: 30 kg N, 60 kg P2O5, 30 kg K2O; Top Dressing 1 at 3 weeks: 30 kg N, 30 kg K2O; Top Dressing 2 at 6 weeks: 30 kg N).
  * **Maize (*Zea mays*):** Basal (30 kg N, 60 kg P2O5, 30 kg K2O) + Top Dressing at 4 weeks (70 kg N) + Top Dressing at 7 weeks (50 kg N).
* **Fruit Research & Development Institute (FRDI, Horana):**
  * **Banana (Ambul / Kolikuttu):** Split application schedule across planting, 2 months, 4 months, 6 months, and post-flowering.
  * **Pineapple (*Ananas comosus*):** Basal and foliar/soil urea + MOP split rates for acidic gravelly soils.

### 3.3 Source 3: National Soil Fertility Baseline Maps (`doa.gov.lk/soil-fertility-map/`)
* **URL:** `https://doa.gov.lk/soil-fertility-map/`
* **Contents:** Laboratory chemical distributions of 17 indicators ($pH$, $EC$, Olsen $P$, exchangeable $K$, $Mg$, $Zn$, $Cu$, $Fe$, $Mn$, $Na$, $Al$, $Co$, $Mo$, $Pb$, $Cd$, $As$) from 9,067 island-wide paddy soil samples.
* **System Utility:** Establishes regional chemical baseline distributions and triggers critical deficiency/toxicity interlocks.

### 3.4 Source 4: SRICANSOL Benchmark Soils Database
* **Source:** Soil Science Society of Sri Lanka / Department of Agriculture monograph (*"Soils of the Wet and Intermediate Zones of Sri Lanka"*, Prof. R.B. Mapa et al.).
* **Target Parameters:**
  * Bulk density ($\text{g/cm}^3$)
  * Particle size distribution ($\%\text{ Sand}, \%\text{ Silt}, \%\text{ Clay}$)
  * Available water holding capacity ($AWC = FC - PWP$)
  * Soil textural classification across Sri Lanka's 7 major agricultural soil associations (Reddish Brown Earths, Low Humic Gley, Red-Yellow Podzolic, Noncalcic Brown, Calcic Latosols, Regosols, Alluvial).

---

## 4. Target Directory Structure & Schemas

The finalized Phase 2 datasets will be organized under `Data/Phase 2/datasets/`:

```
Data/Phase 2/datasets/
├── draft/
│   ├── sri_lanka_fertilizer_recommendation_dataset.csv  # 100+ staged crop fertilizer records
│   ├── sri_lanka_fertilizer_recommendation_dataset.json # Nested hierarchical JSON
│   ├── sri_lanka_fertilizer_season_totals.csv          # Reconciled seasonal target totals
│   └── validation_report.json                          # Full hash and audit manifest
├── gn/
│   ├── raw/                                            # 25 raw HTML district responses
│   └── draft/
│       ├── gn_records.csv                              # ~14,022 island-wide GN divisions
│       ├── gn_records.json                             # Formatted records with links
│       ├── portal_options.json                         # Discovered District/AER/ASC list
│       └── validation_report.json                      # GN coverage verification report
├── soil_fertility/
│   ├── sri_lanka_soil_fertility_parameters.csv         # District baseline & threshold matrix
│   ├── soil_critical_deficiency_limits.json            # DOA deficiency thresholds & corrections
│   └── soil_health_interlock_rules.json               # Acidity & salinity hazard interlocks
└── soil_physics/
    └── sricansol_soil_texture_benchmarks.json          # Hydrologic & physical soil profiles
```

### 4.1 Schema 1: `sri_lanka_fertilizer_recommendation_dataset.csv`
Represents individual fertilizer application events. Every row must tie to an audited DOA/RRDI/HORDI/FCRDI package:

| Column | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `package_id` | String | `rrdi_izdz_irrigated-3_5_month-d86b6a` | Unique compound package identifier |
| `crop_name` | String | `Paddy (Rice)` | Standardized common crop name |
| `crop_category` | String | `Cereal` / `Vegetable` / `Fruit` | Agronomic crop classification |
| `variety_lifespan` | String | `3.5 Month` | Cultivar maturation period |
| `agro_ecological_zone` | String | `Intermediate & Dry Zone` | Regional applicability scope |
| `water_regime` | String | `Irrigated` | `Irrigated`, `Rainfed`, or `Upland` |
| `district_scope` | String | `All` / `Badulla` / `Kalpitiya` | Geographic qualification |
| `application_stage` | String | `Basal` / `Top Dressing 1` / `PI` | Phenological split stage |
| `timing_description` | String | `At planting` / `2 Weeks` / `PI` | Verbatim text from official source |
| `timing_days_after_establishment` | Integer | `0`, `14`, `28`, `42` | Calculated numeric day offset |
| `urea_kg_per_ha` | Float | `50.0` | Recommended Urea per hectare |
| `tsp_kg_per_ha` | Float | `55.0` | Recommended TSP per hectare |
| `mop_kg_per_ha` | Float | `20.0` | Recommended MOP per hectare |
| `znso4_kg_per_ha` | Float | `5.0` | Recommended Zinc Sulphate per hectare |
| `urea_kg_per_acre` | Float | `20.23` | Scaled value ($1\text{ ha} = 2.471\text{ acres}$) |
| `tsp_kg_per_acre` | Float | `22.26` | Scaled value |
| `mop_kg_per_acre` | Float | `8.09` | Scaled value |
| `znso4_kg_per_acre` | Float | `2.02` | Scaled value |
| `source_institution` | String | `RRDI` / `HORDI` / `FCRDI` | Managing research body |
| `source_portal_url` | String | `https://doa.gov.lk/...` | Verifiable government URL |
| `review_status` | String | `AUDITED_SOURCE_MATCH` | Verification flag |

### 4.2 Schema 2: `gn_records.csv`
Represents the complete island-wide Grama Niladhari administration lookup:

| Column | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `district` | String | `Kurunegala` | Administrative District (1 of 25) |
| `ds_division` | String | `Ibbagamuwa` | Divisional Secretariat Division |
| `asc_name` | String | `Batalagoda` | Agrarian Service Centre |
| `gn_division` | String | `784-Batalagoda` | Grama Niladhari Division Name |
| `gn_code` | String | `784` | Official Government GN Code |
| `aer_code` | String | `IL1a` | Mapped Agro-Ecological Region |
| `dominant_soil` | String | `Reddish Brown Earths` | Primary agricultural soil association |
| `source_url` | String | `https://csrforgnd.doa.gov.lk/...` | Source query URL |
| `source_sha256` | String | `a2b244e79b9f...` | SHA-256 snapshot hash |

### 4.3 Schema 3: `sri_lanka_soil_fertility_parameters.csv` & Interlock Rules
Defines regional baseline distributions and hard-rule safety interlocks:

| Parameter | Unit | Critical Deficiency Threshold | Normal / Optimal Range | Toxicity / Excess Threshold | Required In-Season Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Soil $pH$** | $-\log[H^+]$ | $< 5.0$ (Strongly Acidic) | $5.5 - 6.5$ (Paddy), $6.0 - 7.0$ (Highland) | $> 8.0$ (Alkaline) | If $< 5.0$, prescribe $500 - 1000\text{ kg/ha}$ dolomite/lime 2 weeks before fertilizer; withhold TSP. |
| **Salinity ($EC$)** | $\text{dS/m}$ | N/A | $< 1.0\text{ dS/m}$ | $> 2.0\text{ dS/m}$ (Saline hazard) | If $> 2.0$, suppress chemical fertilizer recommendations; issue field flushing/drainage warning. |
| **Available Phosphorus** (Olsen P) | $\text{mg/kg}$ | $< 5.0\text{ ppm}$ (Very Low) | $10.0 - 20.0\text{ ppm}$ | $> 30.0\text{ ppm}$ (Excess) | If $< 5\text{ ppm}$, increase basal TSP $+25\%$. If $> 20\text{ ppm}$, omit basal TSP ($0\%$). |
| **Exchangeable Potassium** ($K$) | $\text{mg/kg}$ | $< 60.0\text{ ppm}$ (Low) | $60.0 - 120.0\text{ ppm}$ | $> 150.0\text{ ppm}$ (High) | If $< 60\text{ ppm}$, increase MOP $+25\%$. If $> 120\text{ ppm}$, reduce MOP $-40\%$. |
| **Zinc ($Zn$)** | $\text{mg/kg}$ | $< 1.0\text{ ppm}$ (Deficient) | $1.0 - 5.0\text{ ppm}$ | $> 10.0\text{ ppm}$ | If $< 1.0\text{ ppm}$, mandate $5\text{ kg/ha}$ $\text{ZnSO}_4$ in basal dressing. |
| **Soil Moisture** | $\%$ | $< 20\%$ (Severe Deficit) | $40\% - 70\%$ (Field Capacity) | $> 95\%$ (Waterlogged) | In highland crops, if moisture $> 90\%$, raise damping-off/root rot warning; advise trenching before broadcasting. |

---

## 5. Step-by-Step Implementation & Scraping Roadmap

```
                                  PHASE 2 EXECUTION ROADMAP
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Stage 1: Island-Wide GN Crawler Execution (All 25 Districts)                                           │
│ • Execute csr_gnd_portal_crawler.py across all 25 districts                                            │
│ • Validate row count (~14,022 rows) and zero empty cells for gn_code/aer_code                          │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Stage 2: Horticultural & Cash Crop Scraping Expansion                                                  │
│ • Add Big Onion, Cucurbits, Maize, Banana, Pineapple to fertilizer_scraping_and_extraction_suite.py   │
│ • Ingest HORDI soil test kit adjustment brackets and calculate kg/ha & kg/acre                        │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Stage 3: Soil Fertility Baseline & Safety Interlock Extraction                                         │
│ • Generate sri_lanka_soil_fertility_parameters.csv from National Soil Survey and DOA critical limits   │
│ • Codify acidity, salinity, and waterlogging safety interlock rules                                   │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Stage 4: SRICANSOL Soil Physics Compilation                                                            │
│ • Structure bulk density, particle size, field capacity, and wilting points for 7 soil groups         │
├────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Stage 5: Agronomic Reconciliation & Acceptance Testing                                                 │
│ • Resolve Wet Zone 3.5m Zn blank cell & document Rainfed Intermediate 4m fallback                      │
│ • Programmatically implement Badulla Tomato TSP reduction exception                                    │
│ • Run full regression test suite with 100% pass verification                                           │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Stage 1: Execute Complete Island-Wide GN Crawler (All 25 Districts)
1. **Target:** `Data/Phase 2/scrapers/csr_gnd_portal_crawler.py`
2. **Execution:**
   ```bash
   python "Data/Phase 2/scrapers/csr_gnd_portal_crawler.py" --kind district --limit 25
   ```
3. **Behavior:**
   * Fetches `https://csrforgnd.doa.gov.lk/` and extracts all 25 district query URLs.
   * Sequentially crawls each district page with a 1.5-second inter-request delay.
   * Saves raw HTML files with SHA-256 hashes in `Data/Phase 2/datasets/gn/raw/`.
   * Parses tables to extract District, DS Division, ASC, GN Division, GN Code, Dominant Soil, and AER Code.
   * Outputs consolidated `gn_records.csv` and `gn_records.json` in `Data/Phase 2/datasets/gn/draft/`.
4. **Validation Check:** Confirm output contains records from all 25 districts (Ampara, Anuradhapura, Badulla, Batticaloa, Colombo, Galle, Gampaha, Hambantota, Jaffna, Kalutara, Kandy, Kegalle, Kilinochchi, Kurunegala, Mannar, Matale, Matara, Monaragala, Mullaitivu, Nuwara Eliya, Polonnaruwa, Puttalam, Ratnapura, Trincomalee, Vavuniya).

### Stage 2: Expand Crop Scraping Suite (Big Onion, Cucurbits, Maize, Banana, Pineapple)
1. **Target:** `Data/Phase 2/scrapers/fertilizer_scraping_and_extraction_suite.py`
2. **Add New Sources to Source Register:**
   Update `SOURCES` dictionary with target URLs and slugs:
   * `fcrdi_big_onion`: Big Onion (*Allium cepa*) from FCRDI Mahailluppallama.
   * `hordi_cucurbits`: Cucurbits (Cucumber / Bitter Gourd) from HORDI Gannoruwa.
   * `fcrdi_maize`: Hybrid Maize from FCRDI guidelines.
   * `frdi_banana`: Banana (Ambul/Kolikuttu) from FRDI Horana.
   * `frdi_pineapple`: Pineapple from FRDI Horana.
3. **Ingest Soil Test Kit Calibration Brackets:**
   * Integrate HORDI Soil Test Kit rules adjusting basal TSP and MOP by $-40\%$ to $+25\%$ based on measured continuous $P$ and $K$ levels.
4. **Execution:**
   ```bash
   python "Data/Phase 2/scrapers/fertilizer_scraping_and_extraction_suite.py"
   ```
5. **Output Verification:** Ensure newly extracted packages pass total sum balance checks ($\sum \text{Splits} = \text{Total}$).

### Stage 3: Synthesize Soil Fertility Baseline & Hazard Interlocks Dataset
1. **Target:** Create `Data/Phase 2/scrapers/build_soil_fertility_parameters.py`
2. **Data Ingestion:**
   * Read the 2,856 georeferenced survey points from `Data/Phase 1/Step 2/national_soil_survey/srilanka_soil_fertility_2856_points.csv`.
   * Aggregate median, 25th percentile, 75th percentile, min, and max for $pH$, $EC$, Olsen $P$, exchangeable $K$, $Mg$, and $Zn$ across all 25 districts.
   * Codify DOA critical deficiency limits and toxicity cutoffs:
     * $pH < 5.0 \implies \text{Lime/Dolomite } 500 - 1000\text{ kg/ha}$, suppress TSP.
     * $EC > 2.0\text{ dS/m} \implies \text{Salinity Hazard, suppress chemical NPK, flush field}$.
     * Olsen $P < 5\text{ ppm} \implies +25\%\text{ TSP}$, Olsen $P > 20\text{ ppm} \implies 0\%\text{ TSP}$.
     * Exch $K < 60\text{ ppm} \implies +25\%\text{ MOP}$, Exch $K > 120\text{ ppm} \implies -40\%\text{ MOP}$.
     * Available $Zn < 1.0\text{ ppm} \implies 5\text{ kg/ha }\text{ZnSO}_4$.
3. **Output Files:**
   * `Data/Phase 2/datasets/soil_fertility/sri_lanka_soil_fertility_parameters.csv`
   * `Data/Phase 2/datasets/soil_fertility/soil_health_interlock_rules.json`

### Stage 4: Structure SRICANSOL Soil Physics Layer
1. **Target:** Create `Data/Phase 2/datasets/soil_physics/sricansol_soil_texture_benchmarks.json`
2. **Parameters Encoded per Soil Association:**
   * **Reddish Brown Earths (RBE - Dry Zone):** Bulk Density $1.52\text{ g/cm}^3$, Sand $62\%$, Clay $28\%$, Field Capacity $22\%$, Wilting Point $11\%$.
   * **Low Humic Gley (LHG - Lowland/Paddy):** Bulk Density $1.40\text{ g/cm}^3$, Sand $38\%$, Clay $44\%$, Field Capacity $32\%$, Wilting Point $18\%$.
   * **Red-Yellow Podzolic (RYP - Wet Zone):** Bulk Density $1.35\text{ g/cm}^3$, Sand $45\%$, Clay $35\%$, Field Capacity $28\%$, Wilting Point $15\%$.
   * **Noncalcic Brown (NCB - Intermediate Zone):** Bulk Density $1.58\text{ g/cm}^3$, Sand $70\%$, Clay $18\%$, Field Capacity $18\%$, Wilting Point $8\%$.
   * **Calcic Latosols (Jaffna Peninsula):** Bulk Density $1.48\text{ g/cm}^3$, Sand $55\%$, Clay $32\%$, Field Capacity $24\%$, Wilting Point $12\%$.
   * **Sandy Regosols (Kalpitiya / Batticaloa):** Bulk Density $1.65\text{ g/cm}^3$, Sand $92\%$, Clay $4\%$, Field Capacity $8\%$, Wilting Point $3\%$.
3. **Application in Inference:** Normalizes raw capacitive soil moisture percentages against available water capacity ($AWC = FC - PWP$) to distinguish true drought stress from low water retention in coarse soils.

### Stage 5: Agronomic Reconciliation, Exceptions & Acceptance Testing
1. **Resolve Wet Zone Irrigated 3.5-Month Rice Zinc Cell:**
   * Source publishes $5\text{ kg/ha}$ total Zinc Sulphate, but application split cells are blank in HTML.
   * Implement official RRDI agronomic rule: Apply $100\%$ of $\text{ZnSO}_4$ ($5\text{ kg/ha}$) as a **Basal** dressing during final land preparation.
2. **Define Rainfed Intermediate/Dry Zone 4-Month Rice Schedule:**
   * RRDI does not publish a 4-month schedule for rainfed intermediate/dry conditions because farmers are discouraged from long-duration cultivars under unreliable rain.
   * Codify recommendation flag: Recommend 3-month or 3.5-month varieties; if 4-month is cultivated, fall back to 3.5-month split rates with an additional 4th top dressing at Heading.
3. **Formalize Badulla Tomato TSP Exception:**
   * In Badulla District (where volcanic/high-P soils prevail), reduce basal TSP from standard $325\text{ kg/ha}$ to $215\text{ kg/ha}$.
   * Implement conditional logic in lookup engine:
     ```python
     if crop == "Tomato" and district.lower() == "badulla":
         tsp_kg_per_ha = 215.0
     ```
4. **Expand Test Suite (`scrapers/tests/`):**
   * Run existing unit tests and add regression tests for all 25 districts, new crop splits, and soil interlock rules:
     ```bash
     python -m unittest discover -s "Data/Phase 2/scrapers/tests" -v
     ```

---

## 6. Mathematical Formulation & Conversion Rules

### 6.1 Conversions between Spatial & Mass Units
Sri Lankan smallholder farming utilizes British imperial and traditional Sinhalese units:
$$1\text{ hectare (ha)} = 2.47105\text{ acres} = 395.368\text{ perches}$$
$$1\text{ acre} = 160\text{ perches} = 4,046.86\text{ m}^2$$
$$1\text{ perch} = 25.293\text{ m}^2$$

To convert published per-hectare dosages ($R_{\text{ha}}$) to field size ($A$ in acres or $P$ in perches):
$$R_{\text{acre}} = \frac{R_{\text{ha}}}{2.47105}$$
$$M_{\text{field}} (\text{kg}) = R_{\text{acre}} \times A = \left(\frac{R_{\text{ha}}}{395.368}\right) \times P$$

### 6.2 Chemical Fertilizer Commercial Sacks & Loose Kilograms
Commercial fertilizers are retailed in $50\text{ kg}$ sacks. The system outputs exact whole sacks and loose remaining kilograms:
$$\text{Sacks}_{50\text{kg}} = \left\lfloor \frac{M_{\text{field}}}{50} \right\rfloor$$
$$\text{Loose}_{\text{kg}} = M_{\text{field}} \pmod{50} = M_{\text{field}} - (50 \times \text{Sacks}_{50\text{kg}})$$
$$\text{Total Bags to Purchase} = \left\lceil \frac{M_{\text{field}}}{50} \right\rceil$$

### 6.3 Real-Time Nutrient Deficit Formulation
For in-season telemetry readings ($N_{\text{meas}}, P_{\text{meas}}, K_{\text{meas}}$ in $\text{mg/kg}$ or calibrated sensor units):
$$\Delta N = \max\left(0,\, Target_N - N_{\text{meas}}\right)$$
$$\Delta P = \max\left(0,\, Target_P - P_{\text{meas}}\right)$$
$$\Delta K = \max\left(0,\, Target_K - K_{\text{meas}}\right)$$

Required elemental nutrients are mapped to commercial fertilizers using active ingredient fractions:
* **Urea ($46\%\text{ N}$):** $M_{\text{Urea}} = \frac{\Delta N}{0.46}$
* **Triple Super Phosphate ($46\%\text{ P}_2\text{O}_5$):** $M_{\text{TSP}} = \frac{\Delta P}{0.46}$
* **Muriate of Potash ($60\%\text{ K}_2\text{O}$):** $M_{\text{MOP}} = \frac{\Delta K}{0.60}$
* **Zinc Sulphate ($21\%\text{ Zn}$):** $M_{\text{ZnSO}_4} = \frac{\Delta Zn}{0.21}$

---

## 7. Acceptance Criteria & Delivery Checklist

Before Phase 2 data is certified as complete, the following gates must be satisfied:

- [ ] **Gate 1: Island-Wide GN Extraction**
  - All 25 administrative districts successfully crawled without HTTP timeout errors.
  - Consolidated `gn_records.csv` contains $> 13,500$ verified GN division records.
  - Zero null or malformed values in `district`, `asc_name`, `gn_code`, and `aer_code`.
- [ ] **Gate 2: Expanded Crop Guideline Coverage**
  - Fertilizer split tables extracted and reconciled for **Big Onion**, **Cucurbits**, **Maize**, **Banana**, and **Pineapple**.
  - Total stage sums equal published seasonal totals within $0.1\text{ kg}$ precision ($\sum Splits = Total$).
- [ ] **Gate 3: Soil Safety Interlocks & Parameters Matrix**
  - `sri_lanka_soil_fertility_parameters.csv` created with baseline distributions for all 25 districts.
  - Programmatic interlock rules active for $pH < 5.0$ (dolomite prescription), $EC > 2.0\text{ dS/m}$ (salinity suppression), and highland soil moisture saturation.
- [ ] **Gate 4: SRICANSOL Texture & Calibration Layer**
  - `sricansol_soil_texture_benchmarks.json` contains physical and hydrological profiles for all 7 major agricultural soil associations.
- [ ] **Gate 5: Automated Regression Testing**
  - All unit and regression tests in `Data/Phase 2/scrapers/tests/` pass with zero failures.
  - Offline replay succeeds using content-addressed snapshots and SHA-256 validation.
