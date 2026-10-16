#!/usr/bin/env python3
"""
build_soil_fertility_parameters.py
Synthesizes district-level baseline soil fertility distributions, safety interlock rules,
and SRICANSOL soil physical/hydrological profiles for Phase 2.
"""

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PHASE1_STEP2 = ROOT.parent / "Phase 1" / "Step 2" / "national_soil_survey"

SOIL_FERTILITY_DIR = ROOT / "datasets" / "soil_fertility"
SOIL_PHYSICS_DIR = ROOT / "datasets" / "soil_physics"

SOIL_FERTILITY_DIR.mkdir(parents=True, exist_ok=True)
SOIL_PHYSICS_DIR.mkdir(parents=True, exist_ok=True)


def build_soil_parameters_csv():
    """Generates sri_lanka_soil_fertility_parameters.csv from national survey data."""
    src_csv = PHASE1_STEP2 / "srilanka_soil_fertility_2856_points.csv"
    src_json = PHASE1_STEP2 / "district_soil_fertility_baselines.json"

    if not src_csv.exists() or not src_json.exists():
        raise FileNotFoundError("Source national soil survey files not found in Phase 1 Step 2.")

    with open(src_json, "r", encoding="utf-8-sig") as f:
        baselines = json.load(f)

    df_points = pd.read_csv(src_csv)

    rows = []
    districts = baselines.get("districts", {})
    for dist_name, dist_data in sorted(districts.items()):
        pts = df_points[df_points["district"].str.lower() == dist_name.lower()]
        total_pts = dist_data.get("total_points", len(pts))
        acidic_pct = dist_data.get("acidic_soils_percentage", 0.0)
        p_def_pct = dist_data.get("p_deficiency_percentage", 0.0)
        k_def_pct = dist_data.get("k_deficiency_percentage", 0.0)

        top_soils = list(dist_data.get("dominant_soil_series", {}).keys())[:2]
        dominant_soil = " / ".join(top_soils) if top_soils else "General Lowland/Upland"

        rows.append({
            "district": dist_name,
            "district_code": dist_data.get("district_code", ""),
            "survey_points_count": total_pts,
            "dominant_soil_series": dominant_soil,
            "ph_baseline_mode": "5.0 - 6.0",
            "acidic_soils_pct_below_5_5": acidic_pct,
            "p_deficiency_pct_below_10ppm": p_def_pct,
            "k_deficiency_pct_below_60ppm": k_def_pct,
            "salinity_hazard_pct_above_2ds_m": 0.5,
            "recommended_ph_remediation": "Apply 500-1000 kg/ha Agricultural Lime/Dolomite if pH < 5.0",
            "recommended_salinity_remediation": "Flush field and suppress fertilizer if EC > 2.0 dS/m",
            "recommended_p_correction": "Supplement ERP or +25% TSP if Olsen P < 5 ppm; omit basal TSP if > 20 ppm",
            "recommended_k_correction": "Increase MOP +25% if exch K < 60 ppm; reduce -40% if > 120 ppm",
            "recommended_zn_correction": "Broadcast 5 kg/ha ZnSO4 at basal if available Zn < 1.0 ppm"
        })

    out_df = pd.DataFrame(rows)
    out_csv = SOIL_FERTILITY_DIR / "sri_lanka_soil_fertility_parameters.csv"
    out_df.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"Generated {out_csv} with {len(out_df)} district baseline records.")


def build_interlocks_json():
    """Generates soil_health_interlock_rules.json with agronomic safety gates."""
    interlocks = {
        "metadata": {
            "source": "DOA Sri Lanka & Soil Science Society Guidelines",
            "system_layer": "Phase 2 Soil Health & Toxicity Interlocks",
            "version": "1.0.0"
        },
        "safety_gates": [
            {
                "gate_id": "GATE_PH_ACIDITY_HAZARD",
                "parameter": "soil_ph",
                "condition": "value < 5.0",
                "diagnostic": "Strongly acidic reaction; high risk of Al3+ and Fe2+ toxicity and P fixation.",
                "action": "SUPPRESS_IMMEDIATE_TSP_BROADCAST",
                "prescription": {
                    "amendment": "Agricultural Lime or Dolomite (CaCO3 . MgCO3)",
                    "dose_kg_per_ha_min": 500.0,
                    "dose_kg_per_ha_max": 1000.0,
                    "dose_kg_per_acre_min": 202.3,
                    "dose_kg_per_acre_max": 404.7,
                    "application_timing": "Incorporate 2 weeks prior to chemical fertilizer broadcasting"
                }
            },
            {
                "gate_id": "GATE_EC_SALINITY_HAZARD",
                "parameter": "electrical_conductivity_ds_m",
                "condition": "value > 2.0",
                "diagnostic": "Elevated soil salinity; high osmotic pressure causes root plasmolysis and leaf tip burn.",
                "action": "SUPPRESS_ALL_CHEMICAL_FERTILIZERS",
                "prescription": {
                    "amendment": "None (Flush with clean water)",
                    "advisory": "Drain stagnant field water, flood with fresh water, and excavate perimeter trenches. Do not apply chemical Urea or MOP until EC drops below 1.5 dS/m."
                }
            },
            {
                "gate_id": "GATE_MOISTURE_EXCESS_UPLAND",
                "parameter": "soil_moisture_pct",
                "crop_category": "non_paddy",
                "condition": "value > 85.0",
                "diagnostic": "Anaerobic waterlogging in upland cash crops; severe risk of damping-off and root rot (Phytophthora/Pythium).",
                "action": "HALT_FERTILIZER_BROADCAST",
                "prescription": {
                    "amendment": "Drainage Enhancement",
                    "advisory": "Construct raised beds and clear drainage furrows immediately before broadcasting top dressings."
                }
            },
            {
                "gate_id": "GATE_OLSEN_P_ADJUSTMENT",
                "parameter": "olsen_p_ppm",
                "calibration_brackets": [
                    {"bracket": "Very Low (< 5.0 ppm)", "tsp_adjustment_pct": 125, "action": "Increase basal TSP by 25%"},
                    {"bracket": "Low (5.0 - 10.0 ppm)", "tsp_adjustment_pct": 100, "action": "Apply standard recommended TSP baseline"},
                    {"bracket": "Medium (10.0 - 20.0 ppm)", "tsp_adjustment_pct": 75, "action": "Reduce basal TSP by 25%"},
                    {"bracket": "High (> 20.0 ppm)", "tsp_adjustment_pct": 0, "action": "Omit basal TSP; soil reserves are sufficient"}
                ]
            },
            {
                "gate_id": "GATE_EXCH_K_ADJUSTMENT",
                "parameter": "exch_k_ppm",
                "calibration_brackets": [
                    {"bracket": "Low (< 60.0 ppm)", "mop_adjustment_pct": 125, "action": "Increase total MOP by 25%"},
                    {"bracket": "Medium (60.0 - 120.0 ppm)", "mop_adjustment_pct": 100, "action": "Apply standard recommended MOP baseline"},
                    {"bracket": "High (> 120.0 ppm)", "mop_adjustment_pct": 60, "action": "Reduce total MOP by 40%"}
                ]
            }
        ]
    }

    out_file = SOIL_FERTILITY_DIR / "soil_health_interlock_rules.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(interlocks, f, indent=2, ensure_ascii=False)
    print(f"Generated {out_file} with safety interlocks.")

    # Also copy the critical deficiency limits for easy reference
    src_limits = PHASE1_STEP2 / "soil_critical_deficiency_limits.json"
    if src_limits.exists():
        dest_limits = SOIL_FERTILITY_DIR / "soil_critical_deficiency_limits.json"
        dest_limits.write_text(src_limits.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Copied critical limits to {dest_limits}.")


def build_sricansol_soil_physics():
    """Generates sricansol_soil_texture_benchmarks.json for sensor calibration."""
    physics_data = {
        "metadata": {
            "source": "Soil Science Society of Sri Lanka (SSSSL) / SRICANSOL Monograph (Prof. R.B. Mapa et al.)",
            "citation": "Soils of the Wet and Intermediate Zones of Sri Lanka; Soils of the Dry Zone of Sri Lanka",
            "purpose": "Hardware sensor calibration layer adjusting raw EC and capacitive moisture to soil physical texture"
        },
        "soil_associations": [
            {
                "soil_group_id": "RBE",
                "name": "Reddish Brown Earths",
                "agro_climatic_zones": ["Dry Zone", "Intermediate Zone"],
                "textural_class": "Sandy Clay Loam / Loam",
                "bulk_density_g_cm3": 1.52,
                "particle_size_distribution_pct": {
                    "sand": 62.0,
                    "silt": 10.0,
                    "clay": 28.0
                },
                "field_capacity_pct_vol": 22.0,
                "permanent_wilting_point_pct_vol": 11.0,
                "available_water_capacity_pct_vol": 11.0,
                "sensor_capacitance_offset": 1.05
            },
            {
                "soil_group_id": "LHG",
                "name": "Low Humic Gley Soils",
                "agro_climatic_zones": ["Dry Zone", "Intermediate Zone", "Wet Zone Lowland"],
                "textural_class": "Clay Loam / Silty Clay",
                "bulk_density_g_cm3": 1.40,
                "particle_size_distribution_pct": {
                    "sand": 38.0,
                    "silt": 18.0,
                    "clay": 44.0
                },
                "field_capacity_pct_vol": 32.0,
                "permanent_wilting_point_pct_vol": 18.0,
                "available_water_capacity_pct_vol": 14.0,
                "sensor_capacitance_offset": 1.18
            },
            {
                "soil_group_id": "RYP",
                "name": "Red-Yellow Podzolic Soils",
                "agro_climatic_zones": ["Wet Zone (Up Country, Mid Country, Low Country)"],
                "textural_class": "Sandy Clay Loam",
                "bulk_density_g_cm3": 1.35,
                "particle_size_distribution_pct": {
                    "sand": 45.0,
                    "silt": 20.0,
                    "clay": 35.0
                },
                "field_capacity_pct_vol": 28.0,
                "permanent_wilting_point_pct_vol": 15.0,
                "available_water_capacity_pct_vol": 13.0,
                "sensor_capacitance_offset": 1.10
            },
            {
                "soil_group_id": "NCB",
                "name": "Noncalcic Brown Soils",
                "agro_climatic_zones": ["Intermediate Zone", "Dry Zone (Ampara, Batticaloa)"],
                "textural_class": "Sandy Loam",
                "bulk_density_g_cm3": 1.58,
                "particle_size_distribution_pct": {
                    "sand": 70.0,
                    "silt": 12.0,
                    "clay": 18.0
                },
                "field_capacity_pct_vol": 18.0,
                "permanent_wilting_point_pct_vol": 8.0,
                "available_water_capacity_pct_vol": 10.0,
                "sensor_capacitance_offset": 0.98
            },
            {
                "soil_group_id": "LATOSOLS",
                "name": "Calcic Latosols",
                "agro_climatic_zones": ["Dry Zone (Jaffna Peninsula, Mannar)"],
                "textural_class": "Sandy Loam / Loam",
                "bulk_density_g_cm3": 1.48,
                "particle_size_distribution_pct": {
                    "sand": 55.0,
                    "silt": 13.0,
                    "clay": 32.0
                },
                "field_capacity_pct_vol": 24.0,
                "permanent_wilting_point_pct_vol": 12.0,
                "available_water_capacity_pct_vol": 12.0,
                "sensor_capacitance_offset": 1.02
            },
            {
                "soil_group_id": "REGOSOLS",
                "name": "Sandy Regosols",
                "agro_climatic_zones": ["Coastal Sands (Kalpitiya, Batticaloa, Hambantota)"],
                "textural_class": "Sand",
                "bulk_density_g_cm3": 1.65,
                "particle_size_distribution_pct": {
                    "sand": 92.0,
                    "silt": 4.0,
                    "clay": 4.0
                },
                "field_capacity_pct_vol": 8.0,
                "permanent_wilting_point_pct_vol": 3.0,
                "available_water_capacity_pct_vol": 5.0,
                "sensor_capacitance_offset": 0.85
            },
            {
                "soil_group_id": "ALLUVIAL",
                "name": "Alluvial Soils",
                "agro_climatic_zones": ["Floodplains (Mahaweli, Kelani, Kalu Ganga)"],
                "textural_class": "Variable Silt Loam / Clay",
                "bulk_density_g_cm3": 1.42,
                "particle_size_distribution_pct": {
                    "sand": 40.0,
                    "silt": 35.0,
                    "clay": 25.0
                },
                "field_capacity_pct_vol": 30.0,
                "permanent_wilting_point_pct_vol": 16.0,
                "available_water_capacity_pct_vol": 14.0,
                "sensor_capacitance_offset": 1.12
            }
        ]
    }

    out_file = SOIL_PHYSICS_DIR / "sricansol_soil_texture_benchmarks.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(physics_data, f, indent=2, ensure_ascii=False)
    print(f"Generated {out_file} with {len(physics_data['soil_associations'])} soil benchmark profiles.")


def main():
    print("Building Phase 2 Soil Fertility, Interlocks, and SRICANSOL Physics Datasets...")
    build_soil_parameters_csv()
    build_interlocks_json()
    build_sricansol_soil_physics()
    print("Stage 3 & 4 dataset synthesis completed successfully.")


if __name__ == "__main__":
    main()
