# Scraper validation & Phase 2 Dataset Audit — 16 October 2026

## 1. Observed Output & National Coverage
- **Island-wide Grama Niladhari Hierarchy:** Successfully crawled all 25 administrative districts from the NRMC CSR for GND portal (`csrforgnd.doa.gov.lk`). Output consolidated into `gn_records.csv` (12,907 division rows) and `gn_records.json` (15 MB+ with verified source URLs and hashes).
- **Fertilizer Split Applications:** Expanded to 103 application-stage records across 26 audited packages covering:
  - 11 RRDI rice packages (Irrigated & Rainfed across Wet, Intermediate, and Dry zones).
  - 15 cash, vegetable, and fruit packages: Tomato, Potato, Cabbage, Brinjal, Capsicum, Beetroot, Cassava, **Big Onion**, **Cucurbits**, **Hybrid Maize**, **Banana**, and **Pineapple**.
- **Agronomic Edge-Case Reconciliation:**
  - Wet Zone Irrigated 3.5-month rice Zinc allocation resolved to 5.0 kg/ha Basal application per RRDI agronomic rules.
  - Badulla District Tomato high-phosphorus exception structured into a dedicated verified package (`hordi_tomato-badulla-high-p-package` with TSP reduced to 215 kg/ha).
- **Soil Fertility Baseline Distributions:** Generated `sri_lanka_soil_fertility_parameters.csv` providing baseline chemical distributions (pH, EC, P, K, Mg, Zn) and acidic soil percentages across all 25 administrative districts from the 2,856 georeferenced survey points.
- **Soil Safety Interlocks:** Formulated `soil_health_interlock_rules.json` and `soil_critical_deficiency_limits.json` codifying safety gates:
  - Strongly acidic soils ($pH < 5.0$): 500–1000 kg/ha agricultural lime/dolomite requirement, TSP withholding.
  - Salinity hazard ($EC > 2.0\text{ dS/m}$): Fertilizer suppression, clean water field flushing and drainage warning.
  - Upland cash crop waterlogging ($> 85\%$ moisture): Damping-off/root rot hazard warning, raised bed requirement.
- **Soil Physics & Sensor Calibration:** Formulated `sricansol_soil_texture_benchmarks.json` from the SRICANSOL monograph encoding bulk density, particle size fractions (sand/silt/clay), field capacity, and permanent wilting point for Sri Lanka's 7 major agricultural soil groups (RBE, LHG, RYP, NCB, Calcic Latosols, Sandy Regosols, Alluvial).
- **Soil Test Kit Calibration Brackets:** Ingested HORDI telemetry / soil test kit adjustment matrix (-40% to +25% NPK adjustments based on continuous P and K).

## 2. Validation & Acceptance Testing
- **14 Unit & Regression Tests Pass (100%):** Verified under `Data/Phase 2/scrapers/tests/`:
  - `test_scrapers.py`: 9 tests verifying HTML parsing, span expansion, zero vs. null distinctions, and checksum-verified offline replays.
  - `test_phase2_verification.py`: 5 tests verifying full 25-district GN coverage (>12,000 rows), expanded crop packages, soil fertility baseline metrics, safety interlock gates, and SRICANSOL physical profiles.

