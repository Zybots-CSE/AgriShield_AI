# Step 2: Machine Learning Training Space & Calibrated Crop Benchmarks

This directory provides the machine learning feature space and Sri Lankan agronomic target vectors used by **Step 2 (Machine Learning Scoring Engine & Nutrient Proximity Matching)**.

---

## Files in this Directory

| File Name | Format | Size | Description |
| :--- | :--- | :--- | :--- |
| `crop_recommendation_kaggle.csv` | CSV | ~150 KB | 2,200 continuous multi-class observations mapping $(N, P, K, \text{temp}, \text{humidity}, pH, \text{rainfall}) \rightarrow \text{Crop}$ across 22 classes. |
| `srilankan_crop_nutrient_benchmarks.csv` | CSV | ~1.66 KB | Calibrated nutrient targets ($N, P, K\text{ kg/ha}$), biological $pH$ bounds, salinity tolerances ($EC_{\max}$), and climatic envelopes for 21 Sri Lankan cultivars. |

---

## Role in Pre-Planting Pipeline

```
[ Measured Soil Telemetry: N, P, K, pH, EC, Temp, Humidity, Rain ]
                             │
                             ▼
 ┌───────────────────────────────────────────────────────────────┐
 │ 1. Probabilistic Machine Learning Classifier (Random Forest)  │
 │    - Trained on crop_recommendation_kaggle.csv (2,200 rows)   │
 │    - Outputs continuous class probability P(Crop | Telemetry) │
 └───────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
 ┌───────────────────────────────────────────────────────────────┐
 │ 2. Agronomic Target Vector Proximity Matching                 │
 │    - References srilankan_crop_nutrient_benchmarks.csv        │
 │    - Calculates normalized Euclidean / Mahalanobis distance   │
 │    - Adjusts ranking according to Sri Lankan regional limits   │
 └───────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
        [ Ranked Candidate Crops with Compatibility % ]
```

---

## Sri Lankan Benchmark Attributes (`srilankan_crop_nutrient_benchmarks.csv`)

| Column Name | Definition |
| :--- | :--- |
| `crop_id` | Unique snake_case system identifier (e.g. `rice_irrigated_dry`, `maize`, `chili`) |
| `crop_name` | Full descriptive agronomic name |
| `category` | Classification: `Field Crop`, `Cash Crop`, `Vegetable`, `Legume`, `Fruit`, `Perennial`, `Tuber` |
| `target_n_kg_ha` | Optimal soil Nitrogen requirement ($\text{kg/ha}$) |
| `target_p_kg_ha` | Optimal soil Phosphorus requirement ($\text{kg/ha}$) |
| `target_k_kg_ha` | Optimal soil Potassium requirement ($\text{kg/ha}$) |
| `ph_min`, `ph_max` | Physiological acceptable soil reaction window |
| `ec_max_ds_m` | Critical electrical conductivity / salinity threshold ($\text{dS/m}$) |
| `opt_temp_min_c`, `opt_temp_max_c` | Optimal vegetative temperature range ($^\circ\text{C}$) |
| `opt_humidity_pct` | Optimal relative humidity ($\%$) |
| `opt_rainfall_mm` | Optimal seasonal / annual rainfall requirement ($\text{mm}$) |

---

## Connection to EDA Notebook
To run the interactive exploratory data analysis, correlation heatmaps, feature distribution plots, and ML simulation, see:
- 📊 **Interactive Notebook:** [`../step_2_exploratory_data_analysis.ipynb`](../step_2_exploratory_data_analysis.ipynb)
