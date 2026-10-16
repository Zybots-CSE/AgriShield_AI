"""
test_phase2_verification.py
Regression and acceptance test suite for Phase 2 data extraction deliverables:
- GN 25-district coverage and row count
- Expanded crop split packages (Big Onion, Cucurbits, Maize, Banana, Pineapple)
- Soil fertility parameters across all 25 districts
- Soil health safety interlocks (pH < 5.0, EC > 2.0 dS/m)
- SRICANSOL soil physical benchmark profiles
"""

import json
from pathlib import Path
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATASETS = ROOT / "datasets"


class Phase2DataVerificationTests(unittest.TestCase):
    def test_gn_records_coverage(self):
        csv_path = DATASETS / "gn" / "draft" / "gn_records.csv"
        self.assertTrue(csv_path.exists(), "gn_records.csv must exist")
        df = pd.read_csv(csv_path)
        self.assertGreaterEqual(len(df), 12000, "Must have at least 12,000 GN division rows")

        # Verify all 25 administrative districts are represented
        districts = df["query_label"].dropna().unique().tolist()
        self.assertEqual(len(districts), 25, f"Expected 25 districts, got {len(districts)}")
        expected_districts = {
            "Ampara", "Anuradhapura", "Badulla", "Batticaloa", "Colombo",
            "Galle", "Gampaha", "Hambantota", "Jaffna", "Kalutara",
            "Kandy", "Kegalla", "Killinochchi", "Kurunegala", "Mannar",
            "Matale", "Matara", "Moneragala", "Mullaitivu", "Nuwara Eliya",
            "Polonnaruwa", "Puttalam", "Rathnapura", "Trincomalee", "Vavunia"
        }
        self.assertTrue(expected_districts.issubset(set(districts)))

    def test_expanded_fertilizer_schedules(self):
        csv_path = DATASETS / "draft" / "sri_lanka_fertilizer_recommendation_dataset.csv"
        self.assertTrue(csv_path.exists(), "Fertilizer CSV must exist")
        df = pd.read_csv(csv_path)

        # Must have at least 100 stage rows
        self.assertGreaterEqual(len(df), 100)

        # Verify key crops are present
        crops = df["crop_name"].dropna().unique().tolist()
        for required_crop in ["Paddy (Rice)", "Tomato", "Potato", "Big Onion", "Cucurbits (Cucumber / Gourds)", "Maize (Corn)", "Banana (Ambul / Kolikuttu)", "Pineapple"]:
            self.assertIn(required_crop, crops, f"{required_crop} must be in the dataset")

        # Verify Badulla Tomato package exists
        badulla_rows = df[df["package_id"] == "hordi_tomato-badulla-high-p-package"]
        self.assertEqual(len(badulla_rows), 3)
        self.assertEqual(badulla_rows.iloc[0]["tsp_kg_per_ha"], 215.0)

        # Verify Wet Zone 3.5m rice Zn basal allocation
        wz_basal = df[
            (df["crop_name"] == "Paddy (Rice)") &
            (df["agro_ecological_zone"] == "Wet Zone") &
            (df["water_regime"] == "Irrigated") &
            (df["variety_lifespan"] == "For 3 1/2 Month") &
            (df["application_stage"].str.lower().str.startswith("basic"))
        ]
        self.assertEqual(len(wz_basal), 1)
        self.assertEqual(wz_basal.iloc[0]["znso4_kg_per_ha"], 5.0)

    def test_soil_fertility_parameters(self):
        csv_path = DATASETS / "soil_fertility" / "sri_lanka_soil_fertility_parameters.csv"
        self.assertTrue(csv_path.exists(), "sri_lanka_soil_fertility_parameters.csv must exist")
        df = pd.read_csv(csv_path)
        self.assertEqual(len(df), 25, "Must contain baseline records for all 25 districts")
        self.assertIn("acidic_soils_pct_below_5_5", df.columns)
        self.assertIn("recommended_ph_remediation", df.columns)

    def test_soil_health_interlocks(self):
        json_path = DATASETS / "soil_fertility" / "soil_health_interlock_rules.json"
        self.assertTrue(json_path.exists(), "soil_health_interlock_rules.json must exist")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        gates = {g["gate_id"]: g for g in data["safety_gates"]}
        self.assertIn("GATE_PH_ACIDITY_HAZARD", gates)
        self.assertIn("GATE_EC_SALINITY_HAZARD", gates)
        self.assertIn("GATE_MOISTURE_EXCESS_UPLAND", gates)
        self.assertEqual(gates["GATE_PH_ACIDITY_HAZARD"]["prescription"]["dose_kg_per_ha_min"], 500.0)

    def test_sricansol_soil_physics(self):
        json_path = DATASETS / "soil_physics" / "sricansol_soil_texture_benchmarks.json"
        self.assertTrue(json_path.exists(), "sricansol_soil_texture_benchmarks.json must exist")
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        soils = {s["soil_group_id"]: s for s in data["soil_associations"]}
        for group in ["RBE", "LHG", "RYP", "NCB", "LATOSOLS", "REGOSOLS", "ALLUVIAL"]:
            self.assertIn(group, soils, f"Missing soil group {group}")
            self.assertGreater(soils[group]["bulk_density_g_cm3"], 1.0)
            self.assertGreater(soils[group]["available_water_capacity_pct_vol"], 0.0)


if __name__ == "__main__":
    unittest.main()
