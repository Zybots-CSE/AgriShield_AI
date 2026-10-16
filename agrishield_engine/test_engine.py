"""
test_engine.py
End-to-End Test Suite for AgriShield Recommendation Engine & API.
Tests spatial resolution, physiological gates, ML scoring, economic ranking,
explainability generation, and FastAPI test client endpoints.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")
import json
from fastapi.testclient import TestClient
from agrishield_engine.app import app

client = TestClient(app)


def test_health():
    print("\n--- [Test 1] Health Check Endpoint ---")
    res = client.get("/health")
    assert res.status_code == 200, f"Health check failed: {res.text}"
    data = res.json()
    print("Health response:", data)
    assert data["status"] == "HEALTHY"
    print("✅ Health check passed!")


def test_scenario_anuradhapura():
    print("\n--- [Test 2] Scenario A: Anuradhapura Dry Zone Probe Telemetry ---")
    payload = {
        "device_id": "PROBE-SL-0042",
        "location": {
            "latitude": 8.3114,
            "longitude": 80.4037,
            "district_fallback": "Anuradhapura"
        },
        "soil_telemetry": {
            "ph": 6.2,
            "ec_ds_m": 0.8,
            "moisture_pct": 28.5,
            "drainage_condition": "well_drained",
            "nitrogen_ppm": 45.0,
            "phosphorus_ppm": 12.0,
            "potassium_ppm": 55.0
        },
        "environmental_telemetry": {
            "temperature_c": 29.5,
            "relative_humidity_pct": 72.0,
            "rainfall_recent_mm": 15.0
        },
        "farm_context": {
            "field_size_acres": 2.0,
            "water_regime": "irrigated",
            "target_season": "yala"
        }
    }

    res = client.post("/api/v1/recommend", json=payload)
    assert res.status_code == 200, f"Recommendation failed: {res.text}"
    data = res.json()

    print(f"Status: {data['status']}")
    print(f"Resolved Zone: {data['spatial_context']['zone_code']} ({data['spatial_context']['zone_name']})")
    print(f"District: {data['spatial_context']['district']}, Season: {data['spatial_context']['active_season']}")
    print(f"Soil Status: {data['soil_health_diagnostic']['ph_status']}, {data['soil_health_diagnostic']['salinity_status']}")
    print(f"Total Recommendations: {len(data['recommendations'])}")

    assert len(data["recommendations"]) > 0, "No recommendations returned!"
    top_crop = data["recommendations"][0]
    print(f"\n🥇 Rank 1 Crop: {top_crop['names']['english']} ({top_crop['names']['sinhala']})")
    print(f"   Composite Rank Score: {top_crop['composite_rank_index']}")
    print(f"   Agronomic Compatibility: {top_crop['agronomic_compatibility_pct']}%")
    print(f"   Projected Net Profit: LKR {top_crop['financial_projections']['projected_net_profit_lkr']:,.2f} for {top_crop['financial_projections']['field_size_acres']} acres")
    print(f"   Profit Margin: {top_crop['financial_projections']['profit_margin_pct']}%")
    print("   Why this crop reasons:")
    for r in top_crop["why_this_crop"]:
        print(f"     • {r}")

    fert = top_crop["in_season_fertilizer_prescription"]["total_requirements"]
    print(f"   Fertilizer Prescriptions: Urea={fert['urea_kg']} kg ({fert['urea_50kg_sacks']} sacks), TSP={fert['tsp_kg']} kg ({fert['tsp_50kg_sacks']} sacks), MOP={fert['mop_kg']} kg")

    print(f"\nRejections Count: {data['rejected_crops_summary']['total_rejected']}")
    print("✅ Anuradhapura scenario passed!")


def test_scenario_hazard_interlock():
    print("\n--- [Test 3] Scenario B: Acid-Saline Hazard Telemetry (Ampara) ---")
    payload = {
        "device_id": "PROBE-SL-0099",
        "location": {
            "latitude": 7.29,
            "longitude": 81.67,
            "district_fallback": "Ampara"
        },
        "soil_telemetry": {
            "ph": 4.4,  # Strongly acidic
            "ec_ds_m": 2.7,  # Saline hazard
            "moisture_pct": 35.0,
            "drainage_condition": "well_drained",
            "nitrogen_ppm": 20.0,
            "phosphorus_ppm": 5.0,
            "potassium_ppm": 25.0
        },
        "environmental_telemetry": {
            "temperature_c": 31.0,
            "relative_humidity_pct": 80.0
        },
        "farm_context": {
            "field_size_acres": 1.0,
            "water_regime": "irrigated"
        }
    }

    res = client.post("/api/v1/recommend", json=payload)
    assert res.status_code == 200, f"Recommendation failed: {res.text}"
    data = res.json()

    alerts = data["soil_health_diagnostic"]["remediation_alerts"]
    print(f"Hazard Alerts Triggered: {len(alerts)}")
    for a in alerts:
        print(f"   ⚠️  [{a['hazard_type']}]: {a['diagnostic']}")
        print(f"       Action: {a['recommended_action']}")

    assert any(a["hazard_type"] == "SEVERE_SOIL_ACIDITY" for a in alerts), "Missing acidity alert!"
    assert any(a["hazard_type"] == "SALINITY_HAZARD" for a in alerts), "Missing salinity hazard alert!"

    # In salinity hazard, chemical fertilizer must be suppressed
    if data["recommendations"]:
        first = data["recommendations"][0]
        fert = first["in_season_fertilizer_prescription"]["total_requirements"]
        print(f"Fertilizer suppression check: Urea={fert['urea_kg']} kg, TSP={fert['tsp_kg']} kg")
        assert fert["urea_kg"] == 0.0, "Urea was not suppressed in saline hazard!"

    print("✅ Acid-Saline Hazard Interlock passed!")


def test_soil_diagnosis_endpoint():
    print("\n--- [Test 4] Soil Diagnosis Endpoint ---")
    payload = {
        "soil_telemetry": {
            "ph": 6.8,
            "ec_ds_m": 0.5,
            "nitrogen_ppm": 25.0,  # Deficient
            "phosphorus_ppm": 7.0,  # Deficient
            "potassium_ppm": 80.0
        }
    }
    res = client.post("/api/v1/diagnose-soil", json=payload)
    assert res.status_code == 200, f"Diagnosis failed: {res.text}"
    data = res.json()
    print("Diagnostic result:", data["soil_health_diagnostic"])
    assert "NITROGEN_DEFICIENT" in data["soil_health_diagnostic"]["deficiency_flags"]
    assert "PHOSPHORUS_DEFICIENT" in data["soil_health_diagnostic"]["deficiency_flags"]
    print("✅ Soil diagnosis endpoint passed!")


if __name__ == "__main__":
    test_health()
    test_scenario_anuradhapura()
    test_scenario_hazard_interlock()
    test_soil_diagnosis_endpoint()
    print("\n==========================================")
    print("🎉 ALL TEST SUITES COMPLETED WITH 100% PASS!")
    print("==========================================")
