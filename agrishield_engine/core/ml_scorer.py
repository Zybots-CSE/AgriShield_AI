"""
ml_scorer.py
Machine Learning Scoring Engine & Sri Lankan Agronomic Target Vector Matcher.
Combines Random Forest classification probabilities with localized benchmark proximity.
"""

import math
import joblib
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional

from agrishield_engine.config import (
    RANDOM_FOREST_MODEL_PATH,
    LABEL_ENCODER_PATH,
    SRILANKA_CROP_BENCHMARKS_CSV,
)


class MLScorer:
    def __init__(
        self,
        model_path=RANDOM_FOREST_MODEL_PATH,
        encoder_path=LABEL_ENCODER_PATH,
        benchmarks_path=SRILANKA_CROP_BENCHMARKS_CSV,
    ):
        self.model = joblib.load(model_path)
        self.encoder = joblib.load(encoder_path)
        self.classes = list(self.encoder.classes_)
        
        # Load Sri Lankan cultivar benchmarks
        self.benchmarks_df = pd.read_csv(benchmarks_path)
        self.benchmarks = self.benchmarks_df.set_index("crop_id").to_dict(orient="index")

    def predict_probabilities(
        self,
        n: float,
        p: float,
        k: float,
        temp: float,
        humidity: float,
        ph: float,
        rainfall: float
    ) -> Dict[str, float]:
        """
        Runs ML Random Forest model inference to compute continuous class probabilities.
        """
        features_df = pd.DataFrame(
            [[n, p, k, temp, humidity, ph, rainfall]],
            columns=['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        )
        probs = self.model.predict_proba(features_df)[0]
        return {cls_name: float(prob) for cls_name, prob in zip(self.classes, probs)}

    def calculate_agronomic_proximity(
        self,
        crop_id: str,
        n: float,
        p: float,
        k: float,
        ph: float,
        temp: float,
        humidity: float,
        rainfall: float
    ) -> float:
        """
        Computes normalized inverse distance S_agro to calibrated Sri Lankan target vectors.
        """
        # Map generic ids to benchmark keys if needed
        bench_key = crop_id
        if bench_key not in self.benchmarks:
            for k_id in self.benchmarks:
                if k_id in crop_id or crop_id in k_id:
                    bench_key = k_id
                    break

        if bench_key not in self.benchmarks:
            return 0.50  # Neutral fallback

        bm = self.benchmarks[bench_key]
        n_target = bm.get("target_n_kg_ha", 80.0)
        p_target = bm.get("target_p_kg_ha", 40.0)
        k_target = bm.get("target_k_kg_ha", 50.0)
        ph_opt = (bm.get("ph_min", 6.0) + bm.get("ph_max", 7.0)) / 2.0

        # Normalized relative Euclidean chemical distance
        delta_n = abs(n - n_target) / max(n_target, 20.0)
        delta_p = abs(p - p_target) / max(p_target, 15.0)
        delta_k = abs(k - k_target) / max(k_target, 20.0)
        delta_ph = abs(ph - ph_opt) / 2.0

        delta_chem = math.sqrt(delta_n**2 + delta_p**2 + delta_k**2 + delta_ph**2)
        s_agro = 1.0 / (1.0 + delta_chem)
        return float(s_agro)

    def score_crops(
        self,
        accepted_crop_ids: List[str],
        n: float,
        p: float,
        k: float,
        ph: float,
        temp: float,
        humidity: float,
        rainfall: float
    ) -> Dict[str, Dict[str, float]]:
        ml_probs = self.predict_probabilities(n, p, k, temp, humidity, ph, rainfall)
        scores = {}

        for crop_id in accepted_crop_ids:
            # Map crop_id to Kaggle class if available
            p_ml = ml_probs.get(crop_id, 0.05)
            # Check partial matching if direct key not in Kaggle classes
            if p_ml == 0.05:
                for cls_name, prob in ml_probs.items():
                    if cls_name in crop_id or crop_id in cls_name:
                        p_ml = max(p_ml, prob)

            s_agro = self.calculate_agronomic_proximity(
                crop_id, n, p, k, ph, temp, humidity, rainfall
            )

            # Combined hybrid score: 45% ML + 55% Agronomic vector
            score_agri = 0.45 * p_ml + 0.55 * s_agro

            scores[crop_id] = {
                "p_ml": float(p_ml),
                "s_agro": float(s_agro),
                "score_agri": float(score_agri),
                "compatibility_pct": round(score_agri * 100.0, 1)
            }

        return scores
