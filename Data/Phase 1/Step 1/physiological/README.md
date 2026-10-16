# Step 1: Physiological & Botanical Datasets

This folder contains agronomic boundary parameters, physiological tolerances, and multilingual taxonomies for 41 canonical crops grown in Sri Lanka.

---

## Files in this Directory

| File Name | Format | Size | Description |
| :--- | :--- | :--- | :--- |
| `crop_physiological_limits.json` | JSON | ~22.3 KB | FAO EcoCrop + DOA HORDI/RRDI/FCRDI survival and optimal bounds: `ph_min`, `ph_max`, `ec_max_ds_m`, `drainage_tolerance`, and `waterlogging_tolerance`. |
| `crop_dictionary.json` | JSON | ~13.0 KB | Multilingual crop taxonomy featuring English names, Sinhala (`name_si`), Tamil (`name_ta`), botanical nomenclature, and alias synonyms for fuzzy matching. |

---

## Key Usage
- **Deterministic Hard-Rule Gate**: Eliminates candidate crops whose physiological requirements conflict with measured probe soil telemetry (e.g. soil acidity, elevated salinity, or waterlogging).
- **Remediation Alerts**: Detects hazard states and prescribes remediation (e.g., lime/dolomite for $pH < 5.0$, flushing for $EC > 2.0\text{ dS/m}$).
- **Multilingual UI**: Translates recommended crop entities into Sinhala and Tamil for local smallholder farmers.
