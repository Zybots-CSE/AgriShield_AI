# Step 2: Kaggle Crop Recommendation Raw Dataset

This folder contains the raw tabular multi-class training data from the Kaggle Precision Agriculture benchmark.

---

## Dataset Details

| Attribute | Details |
| :--- | :--- |
| **Filename** | `Crop_recommendation.csv` |
| **Source** | Kaggle Precision Agriculture Dataset (`atharvaingle/crop-recommendation-dataset`) |
| **Records** | 2,200 continuous rows |
| **Attributes** | 8 columns (`N, P, K, temperature, humidity, ph, rainfall, label`) |
| **Target Classes** | 22 unique crops (100 balanced samples per crop) |

---

## Attributes Description

* `N`: Soil Nitrogen content ratio ($\text{kg/ha}$ or proxy index)
* `P`: Soil Phosphorus content ratio ($\text{kg/ha}$ or proxy index)
* `K`: Soil Potassium content ratio ($\text{kg/ha}$ or proxy index)
* `temperature`: Ambient temperature ($^\circ\text{C}$)
* `humidity`: Relative humidity ($\%$)
* `ph`: Soil reaction ($pH$, scale $0-14$)
* `rainfall`: Annual rainfall ($\text{mm}$)
* `label`: Target crop class (e.g., `rice`, `maize`, `chickpea`, `kidneybeans`, `banana`, `mango`, `grapes`, `watermelon`, `apple`, `orange`, `papaya`, `coconut`, `cotton`, `jute`, `coffee`)

---

## Connection to EDA Notebook
To run the interactive exploratory data analysis, correlation heatmaps, feature distribution plots, and ML simulation, see:
- 📊 **Interactive Notebook:** [`../step_2_exploratory_data_analysis.ipynb`](../step_2_exploratory_data_analysis.ipynb)
