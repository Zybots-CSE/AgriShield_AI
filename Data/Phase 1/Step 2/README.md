# Phase 1: Step 2 — Machine Learning Scoring Engine & Agronomic Matching

This directory contains the empirical training spaces, official varietal fertilizer split schedules, probe calibration guidelines, and national soil survey baselines for **Step 2 (Machine Learning Scoring Engine & Nutrient Proximity Matching)** in the Pre-Planting Crop Selection pipeline, as well as the foundation for **Track 2 (In-Season Nutrient Management & Split Scheduling)**.

---

## Pipeline Context

In the 3-stage Pre-Planting Pipeline:
1. **Stage 1 (Deterministic Spatial & Physiological Filters):** Eliminates unviable crops based on geographic AER boundaries, elevation, drainage, and absolute $pH$/$EC$ survival thresholds.
2. **Stage 2 (Machine Learning Scoring Engine & Agronomic Matching):** Takes candidate crops surviving Stage 1, evaluates raw continuous soil probe telemetry ($N, P, K$, $pH$, $EC$, moisture, temp, humidity, rainfall) against continuous ML probabilistic spaces and Sri Lankan calibrated target vectors, outputting ranked crops with compatibility percentages and staged fertilizer prescriptions.
3. **Stage 3 (Economic Viability Prioritization):** Ranks top compatible crops by net seasonal profit margin ($\text{LKR/acre}$) and commercial farmgate market trends.

---

## Directory Structure

```
Step 2/
├── agronomic_schedules/
│   ├── README.md
│   ├── hordi_vegetable_nutrient_matrices.json   # Cash crops NPK split rates & probe rating brackets
│   ├── rrdi_rice_fertilizer_schedules.json      # 12 varietal paddy schedules (4 zones x 3 durations)
│   └── raw_pdfs/                                # Official DOA Sri Lanka extension manuals
├── kaggle/
│   ├── README.md
│   └── Crop_recommendation.csv                  # 2,200 continuous rows across 22 crop classes
├── ml_training/
│   ├── README.md
│   ├── crop_recommendation_kaggle.csv           # Ingested multi-class ML training space
│   └── srilankan_crop_nutrient_benchmarks.csv   # 21 calibrated Sri Lankan cultivar target vectors
├── national_soil_survey/
│   ├── README.md
│   ├── district_soil_fertility_baselines.json   # Chemical baselines across all 25 districts
│   ├── literature_pdfs/                         # DOA survey research papers & critical limits
│   ├── raw_webmaps/                             # Cached ArcGIS Online webmap JSON layers
│   ├── soil_critical_deficiency_limits.json     # DOA critical limits & remediation rules
│   └── srilanka_soil_fertility_2856_points.csv  # 2,856 georeferenced survey points
├── scrapers/
│   ├── README.md
│   ├── build_step2_datasets.ps1                 # Master dataset consolidation script
│   ├── download_all_pdfs.ps1                    # Automated document downloader
│   ├── download_hordi_guidelines.py             # HORDI Google Drive PDF downloader
│   ├── generate_agronomic_datasets.ps1          # Agronomic JSON/CSV compiler
│   ├── scrape_rrdi_tables.py                    # RRDI web scraper & balance validator
│   ├── scrape_soil_fertility_arcgis.py          # National soil survey ArcGIS extractor
│   └── verify_step2_acceptance.ps1              # 6-phase acceptance test suite (100% pass)
├── STEP_2_EXPLORATORY_DATA_ANALYSIS.md          # Comprehensive EDA technical report
└── step_2_exploratory_data_analysis.ipynb       # Interactive EDA & ML Simulation Notebook
```

---

## Documentation & Interactive Deliverables

- 📊 **Interactive Notebook:** [`step_2_exploratory_data_analysis.ipynb`](./step_2_exploratory_data_analysis.ipynb)
- 📑 **Comprehensive EDA Report:** [`STEP_2_EXPLORATORY_DATA_ANALYSIS.md`](./STEP_2_EXPLORATORY_DATA_ANALYSIS.md)
