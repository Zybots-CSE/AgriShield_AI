# Step 1: Administrative Datasets

This folder contains field-level administrative mappings down to the **Grama Niladhari Division (GND)** and **Agriculture Instructor (AI) Range** level across Sri Lanka.

---

## Files in this Directory

| File Name | Format | Size | Description |
| :--- | :--- | :--- | :--- |
| `srilanka_gnd_soil_aer_mapping.csv` | CSV | ~1.54 MB | 10,834 GND records mapped to district, AI range, AER code, terrain, major soil, and rainfall expectancy. |
| `srilanka_agri_admin_lookup.sqlite` | SQLite3 | ~2.54 MB | High-performance, offline indexed database containing tables `gnd_lookup`, `aer_metadata`, `crop_physiological_limits`, and `crop_dictionary`. |

---

## Key Usage
- **Manual Location Fallback**: When satellite GPS is weak, obscured by forest canopy, or disabled, farmers select `District -> AI Range -> GND` via dropdowns to resolve their AER and soil characteristics.
- **Edge Deployment**: The SQLite database is lightweight and self-contained, allowing instantaneous indexed queries on mobile devices or offline edge hardware.
