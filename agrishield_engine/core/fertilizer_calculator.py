"""
fertilizer_calculator.py
In-Season Nutrient Deficit & Commercial Chemical Fertilizer Formulation Engine.
Converts measured soil deficits into Urea, TSP, and MOP (kg and 50 kg sacks)
with phenological staged split application schedules.
"""

import json
import pandas as pd
from typing import Dict, List, Any

from agrishield_engine.config import (
    SRILANKA_CROP_BENCHMARKS_CSV,
    RRDI_RICE_SCHEDULES_JSON,
    HORDI_VEGETABLE_MATRICES_JSON,
)


class FertilizerCalculator:
    def __init__(
        self,
        benchmarks_path=SRILANKA_CROP_BENCHMARKS_CSV,
        rrdi_path=RRDI_RICE_SCHEDULES_JSON,
        hordi_path=HORDI_VEGETABLE_MATRICES_JSON,
    ):
        self.benchmarks_df = pd.read_csv(benchmarks_path)
        self.benchmarks = self.benchmarks_df.set_index("crop_id").to_dict(orient="index")

        try:
            with open(rrdi_path, "r", encoding="utf-8") as f:
                self.rrdi_schedules = json.load(f)
        except Exception:
            self.rrdi_schedules = []

        try:
            with open(hordi_path, "r", encoding="utf-8") as f:
                self.hordi_matrices = json.load(f)
        except Exception:
            self.hordi_matrices = {}

    def calculate_prescription(
        self,
        crop_id: str,
        n_meas: float,
        p_meas: float,
        k_meas: float,
        field_size_acres: float = 1.0,
        suppress_fertilizer: bool = False
    ) -> Dict[str, Any]:
        """
        Calculates commercial fertilizer mass and staged split schedule.
        """
        if suppress_fertilizer:
            return {
                "field_size_acres": field_size_acres,
                "total_requirements": {
                    "urea_kg": 0.0,
                    "urea_50kg_sacks": 0.0,
                    "tsp_kg": 0.0,
                    "tsp_50kg_sacks": 0.0,
                    "mop_kg": 0.0,
                    "mop_50kg_sacks": 0.0,
                    "zinc_sulphate_kg": 0.0
                },
                "application_schedule": [
                    {
                        "stage_name": "Emergency Soil Remediation",
                        "timing": "Immediate",
                        "urea_kg": 0.0,
                        "tsp_kg": 0.0,
                        "mop_kg": 0.0,
                        "zinc_sulphate_kg": 0.0,
                        "instructions": "Chemical fertilizer suppressed due to severe soil acidity/salinity hazard. Follow soil flushing or liming guidance."
                    }
                ]
            }

        # Resolve benchmark targets
        bench_key = crop_id
        if bench_key not in self.benchmarks:
            for k in self.benchmarks:
                if k in crop_id or crop_id in k:
                    bench_key = k
                    break

        bm = self.benchmarks.get(bench_key, {
            "target_n_kg_ha": 90.0,
            "target_p_kg_ha": 40.0,
            "target_k_kg_ha": 50.0
        })

        target_n = bm.get("target_n_kg_ha", 90.0)
        target_p = bm.get("target_p_kg_ha", 40.0)
        target_k = bm.get("target_k_kg_ha", 50.0)

        # Deficits per hectare
        delta_n = max(0.0, target_n - n_meas)
        delta_p = max(0.0, target_p - p_meas)
        delta_k = max(0.0, target_k - k_meas)

        # Convert to commercial kilograms for given acres
        # 1 ha = 2.471 acres
        ha_fraction = field_size_acres / 2.471
        urea_kg = round((delta_n / 0.46) * ha_fraction, 1)
        tsp_kg = round((delta_p / 0.46) * ha_fraction, 1)
        mop_kg = round((delta_k / 0.60) * ha_fraction, 1)

        urea_sacks = round(urea_kg / 50.0, 2)
        tsp_sacks = round(tsp_kg / 50.0, 2)
        mop_sacks = round(mop_kg / 50.0, 2)

        # Staged split application schedule
        schedule = [
            {
                "stage_name": "Basal (Land Preparation)",
                "timing": "At final land preparation / sowing",
                "urea_kg": round(urea_kg * 0.20, 1),
                "tsp_kg": tsp_kg,  # 100% of TSP applied basal
                "mop_kg": round(mop_kg * 0.30, 1),
                "zinc_sulphate_kg": round(5.0 * ha_fraction, 1),
                "instructions": "Incorporate TSP and basal MOP/Urea thoroughly into the topsoil prior to sowing."
            },
            {
                "stage_name": "Top Dressing 1",
                "timing": "2 - 3 weeks after establishment",
                "urea_kg": round(urea_kg * 0.40, 1),
                "tsp_kg": 0.0,
                "mop_kg": round(mop_kg * 0.35, 1),
                "zinc_sulphate_kg": 0.0,
                "instructions": "Broadcast along crop rows followed by light irrigation. Avoid broadcasting in standing water."
            },
            {
                "stage_name": "Top Dressing 2 / Panicle Initiation",
                "timing": "5 - 7 weeks after establishment",
                "urea_kg": round(urea_kg * 0.40, 1),
                "tsp_kg": 0.0,
                "mop_kg": round(mop_kg * 0.35, 1),
                "zinc_sulphate_kg": 0.0,
                "instructions": "Final vegetative booster for grain/fruit development."
            }
        ]

        return {
            "field_size_acres": field_size_acres,
            "total_requirements": {
                "urea_kg": urea_kg,
                "urea_50kg_sacks": urea_sacks,
                "tsp_kg": tsp_kg,
                "tsp_50kg_sacks": tsp_sacks,
                "mop_kg": mop_kg,
                "mop_50kg_sacks": mop_sacks,
                "zinc_sulphate_kg": round(5.0 * ha_fraction, 1)
            },
            "application_schedule": schedule
        }
