# Phase 1: Step 1 — Spatial & Physiological Datasets

This directory contains the foundational spatial boundaries, administrative mappings, and physiological thresholds for **Step 1 (Deterministic Spatial & Physiological Filters)** in the Pre-Planting Crop Selection pipeline.

---

## Directory Structure

```
Step 1/
├── administrative/
│   ├── README.md
│   ├── srilanka_agri_admin_lookup.sqlite  # Indexed offline SQLite database
│   └── srilanka_gnd_soil_aer_mapping.csv  # 10,834 GND administrative mappings
├── physiological/
│   ├── README.md
│   ├── crop_dictionary.json               # Multilingual Sinhala/Tamil/English taxonomy
│   └── crop_physiological_limits.json    # FAO/DOA pH, EC, and drainage thresholds
├── spatial/
│   ├── README.md
│   ├── aer_summary.json                   # 48 AER zone regional summaries & crop lists
│   └── nrmc_aer_boundaries.geojson        # 347 WGS84 GIS boundary polygons
├── scrapers/
│   ├── build_crop_reference_data.py       # FAO/DOA physiological & taxonomy compiler
│   ├── build_stage1_database.py           # Ingestion compiler & test harness
│   ├── extract_nrmc_aer_geojson.py        # ArcGIS REST API boundary scraper
│   └── scrape_doa_cropsuitability.py      # DOA Crop Suitability portal scraper
├── STEP_1_EXPLORATORY_DATA_ANALYSIS.md    # Comprehensive EDA report
└── step_1_exploratory_data_analysis.ipynb # Interactive EDA & Simulation Notebook
```

---

## Documentation & Interactive Notebooks
- 📊 **Interactive Notebook:** [step_1_exploratory_data_analysis.ipynb](./step_1_exploratory_data_analysis.ipynb)
- 📑 **Comprehensive EDA Report:** [STEP_1_EXPLORATORY_DATA_ANALYSIS.md](./STEP_1_EXPLORATORY_DATA_ANALYSIS.md)
