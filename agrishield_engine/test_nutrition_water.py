"""
test_nutrition_water.py
Comprehensive automated test suite for AgriShield Track 2:
Nutrition, Soil Health & Water Treatment Recommendation System.
Validates hydrological formulas, ML classification, Phase 2 split schedules,
safety interlocks, and FastAPI endpoint execution.
"""

import unittest
from fastapi.testclient import TestClient

from agrishield_engine.app import app
from agrishield_engine.core.pipeline import RecommendationPipeline
from agrishield_engine.schemas import NutritionWaterRequest


class TestNutritionWaterRecommendation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.pipeline = RecommendationPipeline()

    def test_01_anuradhapura_paddy_optimal_recommendation(self):
        """Scenario 1: Anuradhapura 2.5-Acre Paddy Farmer (Optimal soil chemistry)."""
        payload = {
            "device_id": "PROBE-PADDY-001",
            "location": {
                "latitude": 8.3114,
                "longitude": 80.4037,
                "district_fallback": "Anuradhapura"
            },
            "crop_context": {
                "crop_name": "Paddy (Rice)",
                "variety_lifespan": "For 3 1/2 Month",
                "growth_stage": "4 Weeks",
                "days_after_establishment": 28.0,
                "water_regime": "irrigated",
                "field_size_acres": 2.5
            },
            "soil_telemetry": {
                "ph": 6.2,
                "ec_ds_m": 0.45,
                "moisture_pct": 74.0,
                "nitrogen_ppm": 40.0,
                "olsen_p_ppm": 8.5,
                "exch_k_ppm": 55.0,
                "zinc_ppm": 1.2
            },
            "environmental_telemetry": {
                "temperature_c": 30.5,
                "relative_humidity_pct": 78.0,
                "rainfall_recent_mm": 15.0
            }
        }

        response = self.client.post("/api/v1/nutrition-water-treatment", json=payload)
        self.assertEqual(response.status_code, 200, f"Error: {response.text}")
        data = response.json()

        self.assertEqual(data["status"], "APPROVED")
        self.assertTrue(
            "Reddish Brown" in data["soil_physical_profile"]["great_soil_group"] or
            "RBE" in data["soil_physical_profile"]["great_soil_group"]
        )
        self.assertEqual(data["water_treatment_advisory"]["treatment_classification"], "OPTIMAL_NO_TREATMENT_NEEDED")
        self.assertGreater(data["water_treatment_advisory"]["model_confidence_pct"], 80.0)

        # Check immediate stage prescription
        nutri = data["nutrition_prescription"]
        self.assertEqual(nutri["current_stage_identified"], "4 Weeks")
        self.assertGreater(nutri["current_stage_prescription"]["urea_kg"], 50.0)
        self.assertGreater(nutri["current_stage_prescription"]["mop_kg"], 20.0)

        # Total 50 kg sacks
        self.assertGreaterEqual(nutri["procurement_summary"]["urea_50kg_sacks"], 4)
        print("\n[PASS] Test 01: Anuradhapura Paddy Recommendation Passed.")

    def test_02_badulla_tomato_acidity_and_excess_p_interlock(self):
        """Scenario 2: Badulla 60-Perch Tomato Smallholder (Active Acidity & P Accumulation)."""
        payload = {
            "device_id": "PROBE-VEG-002",
            "location": {
                "latitude": 6.9934,
                "longitude": 81.0550,
                "district_fallback": "Badulla"
            },
            "crop_context": {
                "crop_name": "Tomato",
                "growth_stage": "Basal",
                "days_after_establishment": 0.0,
                "water_regime": "rainfed",
                "field_size_acres": 0.375,  # 60 perches
                "field_size_perches": 60.0
            },
            "soil_telemetry": {
                "ph": 4.6,           # Critical acidity!
                "ec_ds_m": 0.40,
                "moisture_pct": 62.0,
                "olsen_p_ppm": 34.0,  # Saturated P reserves!
                "exch_k_ppm": 135.0   # High K
            }
        }

        response = self.client.post("/api/v1/nutrition-water-treatment", json=payload)
        self.assertEqual(response.status_code, 200, f"Error: {response.text}")
        data = response.json()

        self.assertEqual(data["status"], "APPROVED_WITH_ACTIVE_INTERLOCKS")
        self.assertEqual(data["water_treatment_advisory"]["treatment_classification"], "ACIDITY_DOLOMITE_TREATMENT")

        # Verify chemical remediation
        chem = data["water_treatment_advisory"]["chemical_remediation"]
        self.assertTrue(chem["acidity_hazard"])
        self.assertGreater(chem["prescribed_lime_or_dolomite_kg"], 100.0)

        # Verify TSP suppression
        nutri = data["nutrition_prescription"]
        self.assertEqual(nutri["current_stage_prescription"]["tsp_kg"], 0.0)
        self.assertEqual(nutri["procurement_summary"]["total_tsp_kg"], 0.0)
        self.assertEqual(nutri["procurement_summary"]["tsp_50kg_sacks"], 0)
        print("[PASS] Test 02: Badulla Tomato Acidity & High-P Interlock Passed.")

    def test_03_jaffna_coastal_salinity_hazard(self):
        """Scenario 3: Jaffna Coastal Field (Saline Hazard EC > 2.0 dS/m)."""
        payload = {
            "device_id": "PROBE-SALINE-003",
            "location": {
                "latitude": 9.6615,
                "longitude": 80.0255,
                "district_fallback": "Jaffna"
            },
            "crop_context": {
                "crop_name": "Paddy (Rice)",
                "water_regime": "irrigated",
                "field_size_acres": 1.0
            },
            "soil_telemetry": {
                "ph": 7.3,
                "ec_ds_m": 3.4,     # Saline hazard!
                "moisture_pct": 42.0,
                "olsen_p_ppm": 10.0,
                "exch_k_ppm": 85.0
            }
        }

        response = self.client.post("/api/v1/nutrition-water-treatment", json=payload)
        self.assertEqual(response.status_code, 200, f"Error: {response.text}")
        data = response.json()

        self.assertEqual(data["status"], "APPROVED_WITH_ACTIVE_INTERLOCKS")
        self.assertEqual(data["water_treatment_advisory"]["treatment_classification"], "SALINITY_LEACHING_FLUSH")

        chem = data["water_treatment_advisory"]["chemical_remediation"]
        self.assertTrue(chem["salinity_hazard"])
        self.assertGreater(chem["leaching_fraction"], 0.0)

        # All chemical fertilizers withheld
        nutri = data["nutrition_prescription"]
        self.assertEqual(nutri["procurement_summary"]["total_urea_kg"], 0.0)
        self.assertEqual(nutri["procurement_summary"]["total_mop_kg"], 0.0)
        print("[PASS] Test 03: Jaffna Coastal Salinity Leaching Flush Passed.")

    def test_04_upland_deficit_irrigation_demand(self):
        """Scenario 4: Upland Crop Drought Stress (Moisture depleted below allowable threshold)."""
        payload = {
            "device_id": "PROBE-MAIZE-004",
            "location": {
                "latitude": 8.0328,
                "longitude": 80.7514,
                "district_fallback": "Polonnaruwa"
            },
            "crop_context": {
                "crop_name": "Maize (Corn)",
                "growth_stage": "Vegetative",
                "water_regime": "rainfed",
                "field_size_acres": 1.5
            },
            "soil_telemetry": {
                "ph": 6.6,
                "ec_ds_m": 0.30,
                "moisture_pct": 10.5,  # Severely depleted moisture!
                "olsen_p_ppm": 14.0,
                "exch_k_ppm": 70.0
            }
        }

        response = self.client.post("/api/v1/nutrition-water-treatment", json=payload)
        self.assertEqual(response.status_code, 200, f"Error: {response.text}")
        data = response.json()

        self.assertEqual(data["water_treatment_advisory"]["treatment_classification"], "DEFICIT_IRRIGATION_URGENT")
        irrig = data["water_treatment_advisory"]["irrigation_prescription"]
        self.assertEqual(irrig["water_stress_status"], "DEFICIT_IRRIGATION_REQUIRED")
        self.assertGreater(irrig["net_irrigation_depth_mm"], 0.0)
        self.assertGreater(irrig["required_water_volume_liters"], 10000.0)
        self.assertGreater(irrig["estimated_drip_run_minutes"], 60.0)
        print("[PASS] Test 04: Upland Deficit Irrigation Demand Passed.")


if __name__ == "__main__":
    unittest.main()
