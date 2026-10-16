# Step 2: Data Extraction, Ingestion & Validation Modules

This directory contains automated scrapers, data consolidation scripts, and acceptance verification harnesses for **Step 2 (Machine Learning Scoring Engine & Agronomic Matching)**.

---

## Script Inventory

| Script Name | Language | Purpose |
| :--- | :--- | :--- |
| `verify_step2_acceptance.ps1` | PowerShell | Automated acceptance test suite running 6 rigorous checks across RRDI schedule balance, PDF integrity, survey grid completeness, critical limits, ML spaces, and end-to-end simulation. |
| `generate_agronomic_datasets.ps1` | PowerShell | Compiles `rrdi_rice_fertilizer_schedules.json`, `hordi_vegetable_nutrient_matrices.json`, `soil_critical_deficiency_limits.json`, and `srilankan_crop_nutrient_benchmarks.csv`. |
| `scrape_rrdi_tables.py` | Python 3 | Scrapes and parses the 4 DOA RRDI HTML portals and verifies staged split mathematical balance. |
| `scrape_soil_fertility_arcgis.py` | Python 3 | Queries ArcGIS Online REST APIs for the 14 national soil webmaps, extracting 2,856 georeferenced laboratory sampling points. |
| `download_hordi_guidelines.py` | Python 3 | Downloads official HORDI vegetable guides, on-site soil test kit manuals, and DOA literature PDFs from Google Drive endpoints. |
| `download_all_pdfs.ps1` | PowerShell | Automated PowerShell downloader for all HORDI, RRDI, and DOA literature PDFs. |
| `build_step2_datasets.ps1` | PowerShell | Master pipeline processor ensuring directories, datasets, and baselines are populated. |

---

## How to Run Verification

From the repository root or this directory:
```powershell
powershell -ExecutionPolicy Bypass -File "Data/Phase 1/Step 2/scrapers/verify_step2_acceptance.ps1"
```

All 6 acceptance tests verify data directly inside `Data/Phase 1/Step 2/` with zero external dependencies on upper folders.

---

## Connection to EDA Notebook
To run the interactive exploratory data analysis, visualizations, and simulation cells:
- 📊 **Interactive Notebook:** [`../step_2_exploratory_data_analysis.ipynb`](../step_2_exploratory_data_analysis.ipynb)
