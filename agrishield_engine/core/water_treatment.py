"""
water_treatment.py
Hydrological Soil Physics & Water Treatment Recommendation Module.
Implements the SRICANSOL monograph physical soil calibration, soil water retention bounds,
irrigation deficit calculations, and chemical soil/water remediation (liming and salinity leaching).
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List

from agrishield_engine.config import PHASE2_SRICANSOL_PHYSICS_JSON, PHASE2_SOIL_INTERLOCKS_JSON
from agrishield_engine.schemas.nutrition_water import (
    SoilPhysicalProfile,
    ChemicalRemediation,
    IrrigationPrescription,
    WaterTreatmentAdvisory,
)


# District to dominant SRICANSOL Soil Group fallback mapping
DISTRICT_TO_SOIL_GROUP = {
    "Anuradhapura": "RBE",
    "Polonnaruwa": "RBE",
    "Kurunegala": "RBE",
    "Monaragala": "RBE",
    "Hambantota": "RBE",
    "Matale": "RBE",
    "Colombo": "RYP",
    "Gampaha": "RYP",
    "Kalutara": "RYP",
    "Galle": "RYP",
    "Matara": "RYP",
    "Kegalle": "RYP",
    "Ratnapura": "RYP",
    "Rathnapura": "RYP",
    "Kandy": "RYP",
    "Nuwara Eliya": "RYP",
    "Badulla": "RYP",
    "Batticaloa": "NCB",
    "Ampara": "NCB",
    "Trincomalee": "NCB",
    "Jaffna": "LAT",
    "Kilinochchi": "LAT",
    "Killinochchi": "LAT",
    "Mannar": "LAT",
    "Mullaitivu": "LAT",
    "Vavuniya": "LAT",
    "Puttalam": "REG",
}


class WaterTreatmentEngine:
    def __init__(
        self,
        physics_json_path: Path = PHASE2_SRICANSOL_PHYSICS_JSON,
        interlocks_json_path: Path = PHASE2_SOIL_INTERLOCKS_JSON
    ):
        self.soil_groups: Dict[str, Dict[str, Any]] = {}
        try:
            with open(physics_json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data.get("soil_associations", []):
                    self.soil_groups[item["soil_group_id"]] = item
        except Exception as e:
            print(f"[!] Warning: Could not load SRICANSOL physics benchmarks: {e}")

        # Fallback RBE if empty
        if not self.soil_groups:
            self.soil_groups["RBE"] = {
                "soil_group_id": "RBE",
                "name": "Reddish Brown Earths",
                "textural_class": "Sandy Clay Loam / Loam",
                "bulk_density_g_cm3": 1.52,
                "field_capacity_pct_vol": 22.0,
                "permanent_wilting_point_pct_vol": 11.0,
                "available_water_capacity_pct_vol": 11.0,
                "sensor_capacitance_offset": 1.05
            }

    def resolve_soil_profile(
        self,
        district: Optional[str] = None,
        aer_code: Optional[str] = None,
        soil_type_hint: Optional[str] = None
    ) -> SoilPhysicalProfile:
        """
        Resolves the SRICANSOL benchmark physical profile from district, AER, or explicit soil hint.
        """
        group_id = "RBE"
        if soil_type_hint:
            hint_upper = soil_type_hint.upper()
            for gid, profile in self.soil_groups.items():
                if gid in hint_upper or profile["name"].upper() in hint_upper:
                    group_id = gid
                    break
        elif district and district in DISTRICT_TO_SOIL_GROUP:
            group_id = DISTRICT_TO_SOIL_GROUP[district]
        elif aer_code:
            aer_upper = aer_code.upper()
            if aer_upper.startswith("W"):
                group_id = "RYP"
            elif aer_upper.startswith("I"):
                group_id = "RBE"
            elif aer_upper.startswith("D"):
                group_id = "RBE"

        p = self.soil_groups.get(group_id, list(self.soil_groups.values())[0])

        return SoilPhysicalProfile(
            district=district or "Sri Lanka Agronomic Zone",
            agro_ecological_region=aer_code or "National Baseline",
            great_soil_group=p.get("name", "Reddish Brown Earths"),
            textural_class=p.get("textural_class", "Sandy Clay Loam"),
            bulk_density_g_cm3=float(p.get("bulk_density_g_cm3", 1.52)),
            field_capacity_pct=float(p.get("field_capacity_pct_vol", 22.0)),
            permanent_wilting_point_pct=float(p.get("permanent_wilting_point_pct_vol", 11.0)),
            available_water_capacity_pct=float(p.get("available_water_capacity_pct_vol", 11.0)),
            sensor_capacitance_offset=float(p.get("sensor_capacitance_offset", 1.0))
        )

    def calculate_water_treatment_and_irrigation(
        self,
        soil_profile: SoilPhysicalProfile,
        soil_ph: float,
        soil_ec: float,
        moisture_pct: float,
        crop_category: str = "paddy",
        field_acres: float = 1.0,
        irrigation_water_ec: Optional[float] = None
    ) -> Tuple[ChemicalRemediation, IrrigationPrescription, List[str]]:
        """
        Computes chemical soil/water remediation and irrigation deficit based on SRICANSOL retention limits.
        """
        alerts = []
        fc = soil_profile.field_capacity_pct
        pwp = soil_profile.permanent_wilting_point_pct
        awc = max(1.0, fc - pwp)

        # -------------------------------------------------------------
        # 1. Chemical Soil/Water Remediation
        # -------------------------------------------------------------
        acidity_hazard = (soil_ph < 5.0)
        salinity_hazard = (soil_ec > 2.0)

        # Lime dose: standard 300 kg/acre (741 kg/ha) dolomite for pH < 5.0
        lime_kg = round(300.0 * field_acres, 1) if acidity_hazard else 0.0
        amendment_notes = None
        if acidity_hazard:
            alerts.append(f"CRITICAL SOIL ACIDITY HAZARD (pH {soil_ph:.2f} < 5.00): High active aluminum/iron toxicity risk. Phosphorus fixation imminent.")
            amendment_notes = f"Incorporate {lime_kg} kg Agricultural Dolomite (CaCO3 . MgCO3) at 300 kg/acre ({lime_kg/field_acres:.0f} kg/acre) 2 weeks prior to fertilizer application."

        # Leaching fraction: LF = ECw / (5 * ECe - ECw)
        ec_w = irrigation_water_ec if irrigation_water_ec is not None else 0.5
        denom = max(0.1, (5.0 * soil_ec) - ec_w)
        leaching_fraction = round(min(0.50, max(0.05, ec_w / denom)), 3) if salinity_hazard else 0.0

        flushing_guidance = None
        if salinity_hazard:
            alerts.append(f"SALINITY HAZARD (EC {soil_ec:.2f} dS/m > 2.00 dS/m): High root osmotic pressure causing scorch and leaf necrosis.")
            flushing_guidance = (
                f"Suppress all chemical Urea and MOP. Apply freshwater flush with a {leaching_fraction*100:.1f}% leaching fraction. "
                "Excavate perimeter drainage trenches to evacuate saline leachate before re-broadcasting."
            )

        chemical = ChemicalRemediation(
            acidity_hazard=acidity_hazard,
            salinity_hazard=salinity_hazard,
            prescribed_lime_or_dolomite_kg=lime_kg,
            leaching_fraction=leaching_fraction,
            flushing_guidance=flushing_guidance,
            amendment_instructions=amendment_notes
        )

        # -------------------------------------------------------------
        # 2. Hydrological Irrigation Prescriptions
        # -------------------------------------------------------------
        is_paddy = (crop_category.lower() == "paddy" or "rice" in crop_category.lower())
        mad = 0.20 if is_paddy else 0.50  # Management allowable depletion (50% for upland, 20% for paddy)
        root_depth_m = 0.30 if is_paddy else 0.40

        # Current depletion from field capacity
        depletion_from_fc = max(0.0, fc - moisture_pct)
        depletion_pct = round(min(100.0, (depletion_from_fc / awc) * 100.0), 1)

        # Readily Available Water (RAW) depth in mm
        raw_mm = mad * (awc / 100.0) * root_depth_m * 1000.0

        # Net irrigation depth in mm to refill to Field Capacity
        if moisture_pct >= fc:
            net_depth_mm = 0.0
            water_stress = "OPTIMAL_MOISTURE" if moisture_pct <= (fc + 5.0) else "EXCESS_SATURATION"
        elif depletion_pct >= (mad * 100.0):
            net_depth_mm = (depletion_from_fc / 100.0) * root_depth_m * 1000.0
            water_stress = "DEFICIT_IRRIGATION_REQUIRED"
        else:
            net_depth_mm = 0.0
            water_stress = "OPTIMAL_MOISTURE"

        # Check Upland Waterlogging
        if not is_paddy and moisture_pct > 85.0:
            water_stress = "WATERLOGGED_HAZARD"
            alerts.append(f"EXCESS MOISTURE HAZARD ({moisture_pct:.1f}% > 85%): Anaerobic root zone in upland crop. Damping-off and root rot (Phytophthora) danger. Construct raised beds.")

        # Volume calculations
        # 1 mm depth over 1 acre (4,046.86 m2) = 4,046.86 Liters
        liters_per_acre = net_depth_mm * 4046.86
        total_volume_liters = round(liters_per_acre * field_acres, 1)
        perches = field_acres * 160.0
        liters_per_perch = round(total_volume_liters / perches, 1)

        # Drip run time (assuming 2,000 L/hr delivery per acre)
        drip_run_minutes = round((liters_per_acre / 2000.0) * 60.0, 1) if net_depth_mm > 0 else 0.0

        if water_stress == "DEFICIT_IRRIGATION_REQUIRED":
            guidance = (
                f"Soil moisture ({moisture_pct:.1f}%) has fallen below critical management allowable depletion ({mad*100:.0f}% of AWC). "
                f"Apply {total_volume_liters:,.0f} Liters of water ({liters_per_perch:.1f} L/perch) to refill root zone ({drip_run_minutes:.0f} mins drip cycle)."
            )
        elif water_stress == "WATERLOGGED_HAZARD":
            guidance = "Halt all irrigation. Excavate trench furrows to drain standing water immediately."
        elif is_paddy:
            guidance = f"Lowland paddy moisture is well-saturated ({moisture_pct:.1f}%). Maintain standard 2-3 cm standing water head."
        else:
            guidance = f"Soil moisture is in the optimal vegetative zone ({moisture_pct:.1f}%). No supplemental irrigation needed today."

        irrigation = IrrigationPrescription(
            water_stress_status=water_stress,
            current_volumetric_moisture_pct=moisture_pct,
            moisture_depletion_pct=depletion_pct,
            net_irrigation_depth_mm=round(net_depth_mm, 2),
            required_water_volume_liters=total_volume_liters,
            liters_per_perch=liters_per_perch,
            estimated_drip_run_minutes=drip_run_minutes,
            irrigation_guidance=guidance
        )

        return chemical, irrigation, alerts
