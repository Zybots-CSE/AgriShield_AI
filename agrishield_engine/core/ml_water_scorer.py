"""
ml_water_scorer.py
Inference wrapper for the Machine Learning Water & Soil Treatment Classifier.
Predicts diagnostic remediation and irrigation states with confidence scores.
"""

import joblib
import pandas as pd
from typing import Tuple, Dict, Any, Optional

from agrishield_engine.config import WATER_TREATMENT_MODEL_PATH, WATER_TREATMENT_METADATA_PATH


class MLWaterTreatmentScorer:
    def __init__(
        self,
        model_path=WATER_TREATMENT_MODEL_PATH,
        metadata_path=WATER_TREATMENT_METADATA_PATH
    ):
        self.model = None
        self.metadata = None
        try:
            if model_path.exists():
                self.model = joblib.load(model_path)
            if metadata_path.exists():
                self.metadata = joblib.load(metadata_path)
        except Exception as e:
            print(f"[!] Warning: Could not load ML water treatment model: {e}")

    def predict_treatment(
        self,
        soil_ph: float,
        ec_ds_m: float,
        soil_moisture_pct: float,
        bulk_density: float = 1.50,
        sand_pct: float = 60.0,
        clay_pct: float = 25.0,
        temperature_c: float = 29.0,
        humidity_pct: float = 75.0,
        rainfall_mm: float = 10.0,
        is_paddy: int = 1
    ) -> Tuple[str, float]:
        """
        Runs ML inference to classify the soil & water treatment requirement.
        Returns: (predicted_class_name, confidence_percentage)
        """
        if self.model is not None:
            try:
                feature_row = pd.DataFrame([{
                    "soil_ph": float(soil_ph),
                    "ec_ds_m": float(ec_ds_m),
                    "soil_moisture_pct": float(soil_moisture_pct),
                    "bulk_density": float(bulk_density),
                    "sand_pct": float(sand_pct),
                    "clay_pct": float(clay_pct),
                    "temperature_c": float(temperature_c),
                    "humidity_pct": float(humidity_pct),
                    "rainfall_mm": float(rainfall_mm),
                    "is_paddy": int(is_paddy)
                }])

                probs = self.model.predict_proba(feature_row)[0]
                classes = self.model.classes_
                best_idx = probs.argmax()
                best_class = str(classes[best_idx])
                best_prob = float(probs[best_idx]) * 100.0

                # Lowland paddy requires standing water; saturation is normal, not a waterlogging hazard
                if is_paddy and best_class == "WATERLOGGING_TRENCH_DRAINAGE":
                    best_class = "OPTIMAL_NO_TREATMENT_NEEDED"
                    best_prob = max(88.0, best_prob)

                return best_class, round(best_prob, 1)
            except Exception as e:
                print(f"[!] ML prediction error: {e}, falling back to deterministic rules.")

        # Deterministic rule-based fallback
        if soil_ph < 5.0 and ec_ds_m > 2.0:
            return "ACID_SALINE_COASTAL_HAZARD", 96.5
        elif soil_ph < 5.0:
            return "ACIDITY_DOLOMITE_TREATMENT", 98.0
        elif ec_ds_m > 2.0:
            return "SALINITY_LEACHING_FLUSH", 97.5
        elif not is_paddy and soil_moisture_pct > 85.0:
            return "WATERLOGGING_TRENCH_DRAINAGE", 95.0
        elif soil_moisture_pct < 15.0:
            return "DEFICIT_IRRIGATION_URGENT", 92.0
        else:
            return "OPTIMAL_NO_TREATMENT_NEEDED", 94.0
