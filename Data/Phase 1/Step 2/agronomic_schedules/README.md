# Phase 1: Step 2 — Agronomic Schedules & Nutrient Split Matrices

This directory contains official Department of Agriculture (DOA) crop nutrient recommendations, staged phenological split application schedules, and portable soil test kit / telemetry probe calibration brackets for **Step 2 (Machine Learning Scoring Engine & Agronomic Matching)** and **Track 2 (In-Season Nutrient Management)**.

---

## Directory Inventory

| File Name | Format | Size | Description |
| :--- | :--- | :--- | :--- |
| `rrdi_rice_fertilizer_schedules.json` | JSON | ~21.8 KB | 12 complete varietal paddy fertilizer split schedules (4 hydrological zones $\times$ 3 cultivar durations) from the Rice Research & Development Institute (RRDI, Batalagoda). |
| `hordi_vegetable_nutrient_matrices.json` | JSON | ~9.2 KB | Highland and vegetable crop nutrient matrices (Chili, Tomato, Big Onion, Brinjal, Cabbage, Cucurbits) and portable soil test kit rating brackets from HORDI (Gannoruwa). |
| `raw_pdfs/` | Directory | 7 files (~14.8 MB) | Official extension booklets and crop management package PDFs from DOA Sri Lanka. |

---

## Detailed Data Breakdown

### 1. `rrdi_rice_fertilizer_schedules.json`
* **Source:** Rice Research & Development Institute (RRDI, Batalagoda) / DOA Sri Lanka
* **Hydrological Zones Covered:**
  1. `intermediate_dry_zone_irrigated`: Intermediate & Dry Zone under major/minor irrigation
  2. `intermediate_dry_zone_rainfed`: Intermediate & Dry Zone rainfed paddy
  3. `wet_zone_irrigated`: Wet Zone irrigated conditions
  4. `wet_zone_rainfed`: Wet Zone rainfed conditions
* **Cultivar Durations:** 3 Month (e.g. Bg 300, Bg 310), 3.5 Month (Bg 352, Bg 358), and 4 Month (Bg 403, Bg 379-2).
* **Application Splits:** Basal (Week 0), Top Dressing 1 (Week 2), Top Dressing 2 (Week 4), Panicle Initiation (Weeks 6–7), and Heading (Weeks 7–9).
* **Chemical Nutrients:** Urea ($46\%\text{ N}$), Triple Super Phosphate (TSP, $46\%\text{ P}_2\text{O}_5$), Muriate of Potash (MOP, $60\%\text{ K}_2\text{O}$), and Zinc Sulphate ($\text{ZnSO}_4 \cdot 7\text{H}_2\text{O}, 21\%\text{ Zn}$).
* **Integrity:** 100% mathematically balanced between total requirements and split increments.

### 2. `hordi_vegetable_nutrient_matrices.json`
* **Source:** Horticultural Crops Research & Development Institute (HORDI, Gannoruwa)
* **High-Value Cash Crops:**
  - Chili / Capsicum (`chili`)
  - Tomato (`tomato`)
  - Big Onion (`big_onion`)
  - Brinjal (`brinjal`)
  - Cabbage / Cauliflower (`cabbage`)
  - Cucurbits (`cucurbits` — Cucumber, Bitter Gourd, Snake Gourd)
* **Probe Rating Brackets (`soil_test_kit_calibration_matrix`):**
  - **Phosphorus (Olsen P):**
    * Very Low ($< 5\text{ ppm}$): Increase basal TSP by $+25\%$
    * Low ($5 - 10\text{ ppm}$): Apply standard recommended TSP baseline ($100\%$)
    * Medium ($10 - 20\text{ ppm}$): Reduce basal TSP by $-25\%$
    * High ($> 20\text{ ppm}$): Omit basal TSP ($0\%$)
  - **Potassium (Exchangeable K):**
    * Low ($< 60\text{ ppm}$): Increase total MOP by $+25\%$
    * Medium ($60 - 120\text{ ppm}$): Apply standard recommended MOP baseline ($100\%$)
    * High ($> 120\text{ ppm}$): Reduce total MOP by $-40\%$

### 3. `raw_pdfs/` Official Literature
* `HORDI_Hybrid_Vegetables_Package_1.pdf` (533 KB)
* `HORDI_Soil_Test_Kits_Recommendation_Sinhala.pdf` (4.26 MB)
* `HORDI_Soil_Test_Kits_Recommendation_Tamil.pdf` (4.72 MB)
* `HORDI_Yard_Long_Bean_Guideline.pdf` (153 KB)
* `HORDI_Mukunuwenna_Guideline.pdf` (431 KB)
* `HORDI_Gotukola_Guideline.pdf` (647 KB)
* `RRDI_Fertilizer_Recommendation_Booklet_2013.pdf` (3.92 MB)

---

## Connection to EDA Notebook
To run the interactive exploratory data analysis and visual validation for these agronomic schedules, see:
- 📊 **Interactive Notebook:** [`../step_2_exploratory_data_analysis.ipynb`](../step_2_exploratory_data_analysis.ipynb)
