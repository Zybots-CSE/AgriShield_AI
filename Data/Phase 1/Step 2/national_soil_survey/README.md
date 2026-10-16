# Step 2: National Paddy Soil Fertility Survey (DOA Sri Lanka)

This directory houses the comprehensive nationwide soil chemical survey datasets, district fertility baselines, critical agronomic deficiency thresholds, and official reference literature from the **Department of Agriculture (DOA) Sri Lanka**.

---

## Directory Inventory

| File / Folder | Format | Size | Description |
| :--- | :--- | :--- | :--- |
| `srilanka_soil_fertility_2856_points.csv` | CSV | ~860 KB | Consolidated laboratory soil survey dataset covering **2,856 georeferenced sampling points** across all 25 administrative districts in Sri Lanka. |
| `district_soil_fertility_baselines.json` | JSON | ~110 KB | Aggregated statistical baselines (mean, median, IQR, dominant soil series, $pH$ & $EC$ distributions, deficiency counts) for each of the 25 administrative districts. |
| `soil_critical_deficiency_limits.json` | JSON | ~2.0 KB | Official DOA and Soil Science Society of Sri Lanka critical deficiency thresholds and agronomic remediation guidelines. |
| `literature_pdfs/` | Directory | 3 files (~550 KB) | Official DOA research papers and technical guidelines defining sampling protocols and literature critical limits. |
| `raw_webmaps/` | Directory | 7 JSON files (~1.2 MB) | Cached raw GeoJSON responses from ArcGIS Online webmaps for the 14 monitored soil parameters. |

---

## Key Agronomic Parameters (2,856 Grid Points)

Each record in `srilanka_soil_fertility_2856_points.csv` contains 23 georeferenced attributes:
1. `sample_no`: Primary survey identifier
2. `grid_id`: National survey grid index
3. `district_code`, `district`: Administrative district (covers all 25 districts)
4. `sld99_x`, `sld99_y`: Sri Lanka Kandawala / SLD99 grid coordinates
5. `wgs84_lon`, `wgs84_lat`: Standard GPS coordinates (EPSG:4326)
6. `aer_code`: Agro-Ecological Region code (e.g. `DL2a`, `WM1b`, `IL1a`)
7. `climatic_zone`: DRY ZONE, INTERMEDIATE ZONE, or WET ZONE
8. `elevation_zone`: LOW COUNTRY, MID COUNTRY, or UP COUNTRY
9. `soil_series`: Specific Sri Lankan soil series (e.g., *Siyambalanduwa*, *Gal Oya*, *Medawachchiya*)
10. `soil_order`: USDA Soil Taxonomy Order (Alfisols, Ultisols, Inceptisols, Entisols)
11. `major_soil`: Major Great Soil Group association (e.g., Reddish Brown Earths, Low Humic Gley)
12. `terrain`: Topography (Undulating, Rolling, Flat, Hilly)
13. `annual_rf_mm`: 75% rainfall expectancy ($\text{mm}$)
14. `ph_range`: Empirical measured soil reaction ($pH$) bracket
15. `ec_range`: Electrical conductivity bracket ($\text{dS/m}$)
16. `olsen_p_ppm`: Available Phosphorus bracket ($\text{ppm}$ or $\text{mg/kg}$)
17. `exch_k_ppm`: Exchangeable Potassium bracket ($\text{ppm}$)
18. `mg_range`: Exchangeable Magnesium bracket ($\text{cmol/kg}$)
19. `zn_ppm`: Available Zinc bracket ($\text{ppm}$)
20. `land_use`: Associated agricultural land use category

---

## Official Critical Limits (`soil_critical_deficiency_limits.json`)

* **Soil Acidity ($pH < 5.0$):** High hazard for $Al^{3+}$ and $Fe^{2+}$ toxicity, Phosphorus fixation. Remediation: $500 - 1000\text{ kg/ha}$ Agricultural Lime / Dolomite.
* **Electrical Conductivity ($EC > 2.0\text{ dS/m}$):** Salinity hazard inducing osmotic root scorch. Remediation: Flush with standing clean water, suppress mineral fertilizer.
* **Available Phosphorus ($P < 10.0\text{ ppm}$):** Critical deficiency limit. Remediation: Increase basal TSP by $+25\%$ or apply Eppawala Rock Phosphate (ERP).
* **Exchangeable Potassium ($K < 60.0\text{ ppm}$):** Critical deficiency limit. Remediation: Apply supplementary MOP in 2 staged split top dressings.
* **Available Zinc ($Zn < 1.0\text{ ppm}$):** Critical deficiency limit. Remediation: Apply $5\text{ kg/ha}$ Zinc Sulphate Heptahydrate ($\text{ZnSO}_4 \cdot 7\text{H}_2\text{O}$) basal.
* **Exchangeable Magnesium ($Mg < 0.5\text{ cmol/kg}$):** Critical deficiency limit. Remediation: Apply Dolomite ($\text{CaCO}_3 \cdot \text{MgCO}_3$) at $500\text{ kg/ha}$.

---

## Connection to EDA Notebook
To run the interactive exploratory data analysis, geographic distributions, deficiency proportions, and telemetry matching simulations, see:
- 📊 **Interactive Notebook:** [`../step_2_exploratory_data_analysis.ipynb`](../step_2_exploratory_data_analysis.ipynb)
