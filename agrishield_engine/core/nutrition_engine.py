"""
nutrition_engine.py
In-Season Nutrient Deficit Diagnostics & Audited Staged Fertilizer Scheduling Engine.
Grounds recommendations in the audited Phase 2 dataset (103 split stages, 26 packages from RRDI/HORDI/FRDI),
dynamically adjusts quotas based on probe telemetry (Olsen P & Exch K),
enforces Soil Health Interlocks, and converts results to 50 kg sacks, retail kg, and perch grams.
"""

import math
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple

from agrishield_engine.config import (
    PHASE2_FERT_RECOMMENDATIONS_CSV,
    PHASE2_SEASON_TOTALS_CSV,
    PHASE2_CALIBRATION_JSON,
    PHASE2_SOIL_INTERLOCKS_JSON
)
from agrishield_engine.schemas.nutrition_water import (
    StagedFertilizerEvent,
    FertilizerProcurementSummary,
    InSeasonNutritionPrescription,
    CropContextInput,
    InSeasonSoilTelemetry
)


class InSeasonNutritionEngine:
    def __init__(
        self,
        fert_csv_path: Path = PHASE2_FERT_RECOMMENDATIONS_CSV,
        totals_csv_path: Path = PHASE2_SEASON_TOTALS_CSV
    ):
        try:
            self.df_fert = pd.read_csv(fert_csv_path)
            self.df_totals = pd.read_csv(totals_csv_path)
        except Exception as e:
            print(f"[!] Warning: Could not load Phase 2 fertilizer tables: {e}")
            self.df_fert = pd.DataFrame()
            self.df_totals = pd.DataFrame()

    def get_telemetry_calibration_factors(
        self,
        olsen_p_ppm: Optional[float],
        exch_k_ppm: Optional[float]
    ) -> Tuple[float, float, List[str]]:
        """
        Computes dynamic telemetry probe adjustment multipliers for TSP and MOP
        based on continuous Olsen P and Exch K ppm.
        """
        p = olsen_p_ppm if olsen_p_ppm is not None else 10.0
        k = exch_k_ppm if exch_k_ppm is not None else 80.0
        notes = []

        # Phosphorus (Olsen P)
        if p < 5.0:
            p_factor = 1.25
            notes.append(f"Soil Olsen P is Very Low ({p:.1f} ppm < 5.0 ppm): Basal TSP increased by +25%.")
        elif p <= 10.0:
            p_factor = 1.00
            notes.append(f"Soil Olsen P is Low ({p:.1f} ppm): Standard recommended baseline TSP applied.")
        elif p <= 20.0:
            p_factor = 0.75
            notes.append(f"Soil Olsen P is Medium/Optimal ({p:.1f} ppm): Basal TSP reduced by 25% to account for soil reserves.")
        else:
            p_factor = 0.00
            notes.append(f"Soil Olsen P is Saturated ({p:.1f} ppm > 20.0 ppm): Basal TSP completely omitted to prevent nutrient runoff.")

        # Potassium (Exchangeable K)
        if k < 60.0:
            k_factor = 1.25
            notes.append(f"Soil Exch K is Deficient ({k:.1f} ppm < 60.0 ppm): Total MOP increased by +25%.")
        elif k <= 120.0:
            k_factor = 1.00
            notes.append(f"Soil Exch K is Optimal ({k:.1f} ppm): Standard recommended baseline MOP applied.")
        else:
            k_factor = 0.60
            notes.append(f"Soil Exch K is High ({k:.1f} ppm > 120.0 ppm): Total MOP reduced by 40% to save costs.")

        return p_factor, k_factor, notes

    def resolve_best_package(
        self,
        crop_name: str,
        variety_lifespan: Optional[str] = None,
        water_regime: str = "irrigated",
        district: Optional[str] = None
    ) -> str:
        """
        Resolves the exact package_id from the 26 audited packages.
        """
        if self.df_fert.empty:
            return "default_package"

        c_upper = crop_name.strip().lower()
        matched = self.df_fert[self.df_fert['crop_name'].str.lower().str.contains(c_upper, regex=False)]

        if matched.empty:
            # Fallback to closest crop
            for crop in self.df_fert['crop_name'].unique():
                if c_upper in crop.lower() or crop.lower() in c_upper:
                    matched = self.df_fert[self.df_fert['crop_name'] == crop]
                    break

        if matched.empty:
            matched = self.df_fert[self.df_fert['crop_name'] == "Paddy (Rice)"]

        # If rice, filter by water regime and lifespan
        if "paddy" in c_upper or "rice" in c_upper:
            # Check wet zone vs dry/intermediate
            wet_districts = {"Colombo", "Gampaha", "Kalutara", "Galle", "Matara", "Kegalle", "Ratnapura", "Rathnapura"}
            is_wz = district in wet_districts if district else False

            target_zone = "Wet Zone" if is_wz else "Intermediate & Dry Zone"
            zone_matched = matched[matched['agro_ecological_zone'].str.contains(target_zone, case=False, na=False)]
            if not zone_matched.empty:
                matched = zone_matched

            # Water regime
            regime_matched = matched[matched['water_regime'].str.lower() == water_regime.lower()]
            if not regime_matched.empty:
                matched = regime_matched

            # Lifespan
            if variety_lifespan:
                v_matched = matched[matched['variety_lifespan'].str.lower() == variety_lifespan.lower()]
                if not v_matched.empty:
                    matched = v_matched

        # Badulla Tomato exception
        if "tomato" in c_upper and district and "badulla" in district.lower():
            badulla_matched = matched[matched['package_id'].str.contains("badulla", case=False, na=False)]
            if not badulla_matched.empty:
                matched = badulla_matched

        best_package_id = matched['package_id'].iloc[0]
        return best_package_id

    def generate_nutrition_prescription(
        self,
        crop_context: CropContextInput,
        soil_telemetry: InSeasonSoilTelemetry,
        district: Optional[str] = None
    ) -> InSeasonNutritionPrescription:
        """
        Generates immediate growth-stage dose and complete seasonal calendar.
        """
        field_acres = crop_context.field_size_acres
        if crop_context.field_size_perches:
            field_acres = crop_context.field_size_perches / 160.0

        field_perches = round(field_acres * 160.0, 1)
        hectares = field_acres / 2.47105

        package_id = self.resolve_best_package(
            crop_name=crop_context.crop_name,
            variety_lifespan=crop_context.variety_lifespan,
            water_regime=crop_context.water_regime,
            district=district
        )

        p_factor, k_factor, cal_notes = self.get_telemetry_calibration_factors(
            soil_telemetry.olsen_p_ppm, soil_telemetry.exch_k_ppm
        )

        # Evaluate safety interlocks
        interlock_alerts = []
        suppress_fertilizer = False
        suppress_tsp = False

        if soil_telemetry.ph < 5.0:
            suppress_tsp = True
            interlock_alerts.append(f"INTERLOCK GATE_PH_ACIDITY: Soil pH {soil_telemetry.ph:.2f} is strongly acidic (< 5.0). Basal TSP suppressed until liming.")

        if soil_telemetry.ec_ds_m > 2.0:
            suppress_fertilizer = True
            interlock_alerts.append(f"INTERLOCK GATE_EC_SALINITY: Soil EC {soil_telemetry.ec_ds_m:.2f} dS/m exceeds saline hazard limit (2.0 dS/m). All chemical fertilizers withheld.")

        is_paddy = ("paddy" in crop_context.crop_name.lower() or "rice" in crop_context.crop_name.lower())
        if not is_paddy and soil_telemetry.moisture_pct > 85.0:
            interlock_alerts.append(f"INTERLOCK GATE_MOISTURE_EXCESS: Soil moisture {soil_telemetry.moisture_pct:.1f}% indicates waterlogging. Suppress top dressing and drain field.")

        # Query split stages
        pkg_df = self.df_fert[self.df_fert['package_id'] == package_id].copy() if not self.df_fert.empty else pd.DataFrame()

        seasonal_schedule: List[StagedFertilizerEvent] = []
        current_event: Optional[StagedFertilizerEvent] = None

        target_stage_name = crop_context.growth_stage.lower() if crop_context.growth_stage else None
        target_days = crop_context.days_after_establishment

        best_stage_diff = 999999.0
        matched_stage_idx = 0

        for idx, (_, row) in enumerate(pkg_df.iterrows()):
            stage_name = str(row['application_stage'])
            timing_desc = str(row['timing_description']) if pd.notna(row['timing_description']) else stage_name
            timing_days = float(row['timing_days_after_establishment']) if pd.notna(row['timing_days_after_establishment']) else None

            # Base per ha
            u_ha = float(row['urea_kg_per_ha']) if pd.notna(row['urea_kg_per_ha']) else 0.0
            t_ha = float(row['tsp_kg_per_ha']) if pd.notna(row['tsp_kg_per_ha']) else 0.0
            m_ha = float(row['mop_kg_per_ha']) if pd.notna(row['mop_kg_per_ha']) else 0.0
            z_ha = float(row['znso4_kg_per_ha']) if pd.notna(row['znso4_kg_per_ha']) else 0.0

            # Apply telemetry factors & safety interlocks
            if suppress_fertilizer:
                u_ha = t_ha = m_ha = z_ha = 0.0
            else:
                if suppress_tsp:
                    t_ha = 0.0
                else:
                    t_ha = t_ha * p_factor
                m_ha = m_ha * k_factor

            # Scale to farm size
            urea_kg = round(u_ha * hectares, 2)
            tsp_kg = round(t_ha * hectares, 2)
            mop_kg = round(m_ha * hectares, 2)
            znso4_kg = round(z_ha * hectares, 2)

            urea_g_perch = round((urea_kg / field_perches) * 1000.0, 1)
            tsp_g_perch = round((tsp_kg / field_perches) * 1000.0, 1)
            mop_g_perch = round((mop_kg / field_perches) * 1000.0, 1)
            znso4_g_perch = round((znso4_kg / field_perches) * 1000.0, 1)

            # Build stage instruction
            parts = []
            if urea_kg > 0:
                parts.append(f"{urea_kg:.1f} kg Urea ({urea_g_perch:.1f} g/perch)")
            if tsp_kg > 0:
                parts.append(f"{tsp_kg:.1f} kg TSP ({tsp_g_perch:.1f} g/perch)")
            if mop_kg > 0:
                parts.append(f"{mop_kg:.1f} kg MOP ({mop_g_perch:.1f} g/perch)")
            if znso4_kg > 0:
                parts.append(f"{znso4_kg:.1f} kg ZnSO4 ({znso4_g_perch:.1f} g/perch)")

            instructions = f"Broadcast: {', '.join(parts)}" if parts else "No chemical fertilizer application for this stage."

            event = StagedFertilizerEvent(
                stage_name=stage_name,
                timing_description=timing_desc,
                timing_days_after_establishment=timing_days,
                urea_kg=urea_kg,
                tsp_kg=tsp_kg,
                mop_kg=mop_kg,
                znso4_kg=znso4_kg,
                urea_perch_g=urea_g_perch,
                tsp_perch_g=tsp_g_perch,
                mop_perch_g=mop_g_perch,
                znso4_perch_g=znso4_g_perch,
                instructions=instructions
            )
            seasonal_schedule.append(event)

            # Match current stage
            if target_stage_name and target_stage_name in stage_name.lower():
                current_event = event
            elif target_days is not None and timing_days is not None:
                diff = abs(target_days - timing_days)
                if diff < best_stage_diff:
                    best_stage_diff = diff
                    matched_stage_idx = idx

        if current_event is None and seasonal_schedule:
            current_event = seasonal_schedule[matched_stage_idx]

        # Calculate seasonal totals and 50 kg sacks
        tot_urea = sum(s.urea_kg for s in seasonal_schedule)
        tot_tsp = sum(s.tsp_kg for s in seasonal_schedule)
        tot_mop = sum(s.mop_kg for s in seasonal_schedule)
        tot_zn = sum(s.znso4_kg for s in seasonal_schedule)

        procurement = FertilizerProcurementSummary(
            total_urea_kg=round(tot_urea, 1),
            total_tsp_kg=round(tot_tsp, 1),
            total_mop_kg=round(tot_mop, 1),
            total_znso4_kg=round(tot_zn, 1),
            urea_50kg_sacks=math.ceil(tot_urea / 50.0),
            tsp_50kg_sacks=math.ceil(tot_tsp / 50.0),
            mop_50kg_sacks=math.ceil(tot_mop / 50.0)
        )

        guidance_notes = cal_notes.copy()
        if suppress_fertilizer:
            guidance_notes.append("Emergency Soil Remediation Active: Flush field with fresh water and re-test EC before purchasing fertilizers.")
        else:
            guidance_notes.append(
                f"Procure {procurement.urea_50kg_sacks} sack(s) Urea, {procurement.tsp_50kg_sacks} sack(s) TSP, and {procurement.mop_50kg_sacks} sack(s) MOP for the full cultivation season."
            )

        return InSeasonNutritionPrescription(
            crop_name=crop_context.crop_name,
            package_id=package_id,
            field_acres=round(field_acres, 2),
            field_perches=field_perches,
            current_stage_identified=current_event.stage_name if current_event else "Basal",
            current_stage_prescription=current_event or seasonal_schedule[0],
            seasonal_schedule=seasonal_schedule,
            procurement_summary=procurement,
            telemetry_calibration_multipliers={"olsen_p_factor": p_factor, "exch_k_factor": k_factor},
            safety_interlock_alerts=interlock_alerts,
            farmer_guidance_notes=guidance_notes
        )
