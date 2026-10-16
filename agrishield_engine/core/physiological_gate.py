"""
physiological_gate.py
Deterministic Physiological Hard-Rule Gate & Toxicity Interlock Engine.
Queries FAO EcoCrop & DOA thresholds to filter out biological impossibilities
and generate soil remediation prescriptions.
"""

import json
from typing import Dict, List, Any, Tuple
from agrishield_engine.config import CROP_PHYSIOLOGICAL_JSON, SOIL_CRITICAL_LIMITS_JSON


class PhysiologicalGate:
    def __init__(self, physio_path=CROP_PHYSIOLOGICAL_JSON, limits_path=SOIL_CRITICAL_LIMITS_JSON):
        with open(physio_path, "r", encoding="utf-8") as f:
            self.crop_limits = json.load(f)
            
        with open(limits_path, "r", encoding="utf-8") as f:
            self.soil_critical = json.load(f)

    def evaluate_soil_health(self, ph: float, ec: float) -> Tuple[str, str, List[Dict[str, str]], List[str]]:
        alerts = []
        deficiencies = []

        # Soil pH Status & Acidity Interlock
        if ph < 5.0:
            ph_status = f"STRONGLY_ACIDIC ({ph:.2f})"
            alerts.append({
                "hazard_type": "SEVERE_SOIL_ACIDITY",
                "diagnostic": f"Measured pH ({ph:.2f}) is below critical threshold 5.0. High risk of Aluminum (Al3+) and Iron (Fe2+) toxicity and Phosphorus lock-up.",
                "recommended_action": "Apply Agricultural Lime or Dolomite at 500 - 1000 kg/ha 2 weeks prior to sowing/planting."
            })
        elif ph < 5.5:
            ph_status = f"MODERATELY_ACIDIC ({ph:.2f})"
        elif ph <= 7.5:
            ph_status = f"OPTIMAL ({ph:.2f})"
        else:
            ph_status = f"ALKALINE ({ph:.2f})"
            alerts.append({
                "hazard_type": "ALKALINE_SOIL_HAZARD",
                "diagnostic": f"Measured pH ({ph:.2f}) is alkaline. May limit micronutrient uptake (Zinc, Iron).",
                "recommended_action": "Incorporate organic matter, farmyard manure, and sulfur-based amendments."
            })

        # Salinity Status & Osmotic Interlock
        if ec < 1.0:
            salinity_status = f"NON_SALINE ({ec:.2f} dS/m)"
        elif ec <= 2.0:
            salinity_status = f"SLIGHTLY_SALINE ({ec:.2f} dS/m)"
        else:
            salinity_status = f"SALINE_HAZARD ({ec:.2f} dS/m)"
            alerts.append({
                "hazard_type": "SALINITY_HAZARD",
                "diagnostic": f"Measured EC ({ec:.2f} dS/m) exceeds critical salinity threshold (2.0 dS/m). Severe osmotic stress danger.",
                "recommended_action": "Suppress chemical fertilizers immediately. Drain standing water and flush the field with fresh water."
            })

        return ph_status, salinity_status, alerts, deficiencies

    def filter_candidate_crops(
        self,
        candidate_crop_ids: List[str],
        ph: float,
        ec: float,
        drainage: str = "well_drained"
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        accepted = []
        rejected = []

        for crop_id in candidate_crop_ids:
            if crop_id not in self.crop_limits:
                continue

            lim = self.crop_limits[crop_id]
            reasons = []

            # pH Rule Check
            ph_min = lim.get("ph_min", 4.0)
            ph_max = lim.get("ph_max", 8.5)
            if ph < ph_min:
                reasons.append(f"Soil pH ({ph:.2f}) is below crop minimum tolerance ({ph_min:.1f})")
            elif ph > ph_max:
                reasons.append(f"Soil pH ({ph:.2f}) exceeds crop maximum tolerance ({ph_max:.1f})")

            # Salinity Rule Check
            ec_max = lim.get("ec_max_ds_m", 2.0)
            if ec > ec_max:
                reasons.append(f"Soil EC ({ec:.2f} dS/m) exceeds maximum salinity tolerance ({ec_max:.1f} dS/m)")

            # Waterlogging & Drainage Check
            waterlogging_tol = lim.get("waterlogging_tolerance", False)
            if drainage == "poorly_drained" and not waterlogging_tol:
                reasons.append("Crop is intolerant to poorly drained or waterlogged soil conditions")

            if reasons:
                rejected.append({
                    "crop_id": crop_id,
                    "name_en": lim.get("name_en", crop_id),
                    "rejection_reasons": reasons
                })
            else:
                accepted.append({
                    "crop_id": crop_id,
                    "name_en": lim.get("name_en", crop_id),
                    "name_si": lim.get("name_si", ""),
                    "name_ta": lim.get("name_ta", ""),
                    "category": lim.get("category", "General"),
                    "ph_opt_min": lim.get("ph_opt_min", ph_min),
                    "ph_opt_max": lim.get("ph_opt_max", ph_max),
                    "ec_max_ds_m": ec_max,
                    "drainage_tolerance": lim.get("drainage_tolerance", "well_drained"),
                    "waterlogging_tolerance": waterlogging_tol
                })

        return accepted, rejected
