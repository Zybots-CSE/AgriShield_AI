# Step 1: Spatial Datasets

This folder contains GIS boundary layers and regional metadata for Sri Lanka's **46 Agro-Ecological Regions (AER)** mapped by the Natural Resources Management Centre (NRMC).

---

## Files in this Directory

| File Name | Format | Size | Description |
| :--- | :--- | :--- | :--- |
| `nrmc_aer_boundaries.geojson` | GeoJSON (EPSG:4326) | ~6.48 MB | 347 WGS84 polygons with AER attributes and DOA crop recommendations per zone. |
| `aer_summary.json` | JSON | ~79.2 KB | Aggregated dictionary of all 48 zones (46 standard + 2 transitions) with soil, terrain, rainfall, and suitable crop arrays. |

---

## Key Usage
- **Point-in-Polygon Resolver**: Maps GPS coordinates `(latitude, longitude)` directly to an AER zone code (e.g. `DL1b`, `WM2b`, `WU1`).
- **DOA Crop Candidate Extraction**: Queries `all_suitable_crops` for the assigned AER to establish the baseline candidate crop list.
