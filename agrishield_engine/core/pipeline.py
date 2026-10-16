"""
pipeline.py
Master Recommendation & Soil Diagnostic Pipeline Orchestrator.
Wires Spatial Gate -> Physiological Hard-Rule Gate -> ML Scorer -> Economic Prioritizer -> Explainability Engine.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional

from agrishield_engine.config import (
    CROP_DICTIONARY_JSON,
    AER_SUMMARY_PATH,
    CROP_PHYSIOLOGICAL_JSON,
)
from agrishield_engine.schemas import (
    RecommendationRequest,
    RecommendationResponse,
    SoilDiagnosisRequest,
    SoilDiagnosisResponse,
    SpatialContext,
    SoilHealthDiagnostic,
    SoilRemediationAlert,
    CropRecommendation,
    FinancialProjections,
    CommercialFertilizerPrescription,
    FertilizerStage,
    RejectedCropRecord,
    RejectedCropsSummary,
    TrilingualCropNames,
)
from agrishield_engine.core.spatial_resolver import SpatialAERResolver
from agrishield_engine.core.physiological_gate import PhysiologicalGate
from agrishield_engine.core.ml_scorer import MLScorer
from agrishield_engine.core.fertilizer_calculator import FertilizerCalculator
from agrishield_engine.core.economic_prioritizer import EconomicPrioritizer
from agrishield_engine.core.explainability import ExplainabilityEngine


class RecommendationPipeline:
    def __init__(self):
        print("[*] Initializing AgriShield Decision Pipeline components...")
        self.spatial_resolver = SpatialAERResolver()
        self.physio_gate = PhysiologicalGate()
        self.ml_scorer = MLScorer()
        self.fertilizer_calc = FertilizerCalculator()
        self.economic_prioritizer = EconomicPrioritizer()
        self.explainability = ExplainabilityEngine()

        # Load Crop Dictionary & Build Reverse Synonym Lookup
        with open(CROP_DICTIONARY_JSON, "r", encoding="utf-8") as f:
            self.crop_dict = json.load(f)

        self.synonym_map = {}
        for crop_id, data in self.crop_dict.items():
            self.synonym_map[crop_id.lower().strip()] = crop_id
            name_en = data.get("name_en", "")
            if name_en:
                self.synonym_map[name_en.lower().strip()] = crop_id
            for syn in data.get("synonyms", []):
                self.synonym_map[syn.lower().strip()] = crop_id

        # Also load physiological limits for specs
        with open(CROP_PHYSIOLOGICAL_JSON, "r", encoding="utf-8") as f:
            self.physio_limits = json.load(f)

        print("[+] AgriShield Pipeline initialized and ready for inference!")

    def resolve_crop_id(self, raw_name: str) -> Optional[str]:
        cleaned = raw_name.lower().strip()
        if cleaned in self.synonym_map:
            return self.synonym_map[cleaned]
        for syn, cid in self.synonym_map.items():
            if syn in cleaned or cleaned in syn:
                return cid
        return None

    def get_candidate_crops_for_aer(self, aer_props: Dict[str, Any]) -> List[str]:
        raw_list = []
        raw_list.extend(aer_props.get("suitable_cash_crops", []))
        raw_list.extend(aer_props.get("suitable_field_crops", []))
        raw_list.extend(aer_props.get("suitable_fruits", []))
        raw_list.extend(aer_props.get("suitable_perennials", []))

        resolved_ids = set()
        for r_name in raw_list:
            cid = self.resolve_crop_id(r_name)
            if cid:
                resolved_ids.add(cid)

        # Ensure essential Sri Lankan staples/cash crops are present in evaluation pool
        default_pool = {"lowland_paddy", "chili", "big_onion", "maize", "tomato", "cowpea", "green_gram"}
        resolved_ids.update(default_pool)
        return sorted(list(resolved_ids))

    def run_recommendation(self, req: RecommendationRequest) -> RecommendationResponse:
        req_id = f"req-{uuid.uuid4().hex[:8]}"
        timestamp = datetime.utcnow().isoformat() + "Z"

        lat = req.location.latitude
        lon = req.location.longitude
        ph = req.soil_telemetry.ph
        ec = req.soil_telemetry.ec_ds_m
        drainage = req.soil_telemetry.drainage_condition
        n = req.soil_telemetry.nitrogen_ppm
        p = req.soil_telemetry.phosphorus_ppm
        k = req.soil_telemetry.potassium_ppm

        # Environmental telemetry defaults if missing
        temp = req.environmental_telemetry.temperature_c if req.environmental_telemetry and req.environmental_telemetry.temperature_c else 28.0
        humidity = req.environmental_telemetry.relative_humidity_pct if req.environmental_telemetry and req.environmental_telemetry.relative_humidity_pct else 75.0
        rainfall = req.environmental_telemetry.rainfall_recent_mm if req.environmental_telemetry and req.environmental_telemetry.rainfall_recent_mm else 80.0

        field_size = req.farm_context.field_size_acres if req.farm_context else 1.0
        water_regime = req.farm_context.water_regime if req.farm_context else "irrigated"
        target_season = req.farm_context.target_season if req.farm_context else "auto"

        # 1. Spatial Resolution
        aer_props = self.spatial_resolver.resolve_gps(lat, lon)
        if not aer_props and req.location.district_fallback:
            aer_props = self.spatial_resolver.resolve_by_admin(
                req.location.district_fallback, req.location.gnd_fallback
            )

        if not aer_props:
            # Fallback to general Dry Zone low country if point falls just outside border
            aer_props = {
                "zone_code": "DL1b",
                "zone_name": "Dry Zone Low Country 1b",
                "climatic_zone": "DRY ZONE",
                "elevation_zone": "LOW COUNTRY",
                "soil_type": "Reddish Brown Earths & Low Humic Gley Soils",
                "terrain": "Undulating",
                "rainfall_expectancy_mm": ">900 mm",
                "suitable_cash_crops": ["Chilli", "Big Onion", "Tomato", "Maize"],
                "suitable_field_crops": ["Rice", "Cowpea", "Greengram"],
                "suitable_fruits": ["Banana", "Papaya"],
                "suitable_perennials": ["Coconut"]
            }

        zone_code = aer_props.get("zone_code", "DL1b")
        zone_name = aer_props.get("zone_name", "Dry Zone Low Country")
        district = self.spatial_resolver.get_district_for_coords(lat, lon, req.location.district_fallback)
        season = self.spatial_resolver.determine_season(target_season)

        spatial_ctx = SpatialContext(
            zone_code=zone_code,
            zone_name=zone_name,
            district=district,
            climatic_zone=aer_props.get("climatic_zone", "DRY ZONE"),
            elevation_zone=aer_props.get("elevation_zone", "LOW COUNTRY"),
            soil_type=aer_props.get("soil_type", "Reddish Brown Earths"),
            terrain=aer_props.get("terrain", "Undulating"),
            active_season=season,
            rainfall_expectancy=aer_props.get("rainfall_expectancy_mm", ">900 mm")
        )

        # 2. Soil Health Diagnostic & Toxicity Interlocks
        ph_status, salinity_status, alerts_raw, def_flags = self.physio_gate.evaluate_soil_health(ph, ec)
        remediation_alerts = [
            SoilRemediationAlert(
                hazard_type=a["hazard_type"],
                diagnostic=a["diagnostic"],
                recommended_action=a["recommended_action"]
            )
            for a in alerts_raw
        ]

        if n < 40.0:
            def_flags.append("NITROGEN_DEFICIENT")
        if p < 10.0:
            def_flags.append("PHOSPHORUS_DEFICIENT")
        if k < 60.0:
            def_flags.append("POTASSIUM_DEFICIENT")

        soil_health = SoilHealthDiagnostic(
            measured_ph=ph,
            measured_ec_ds_m=ec,
            ph_status=ph_status,
            salinity_status=salinity_status,
            deficiency_flags=def_flags,
            remediation_alerts=remediation_alerts
        )

        suppress_fert = (ec > 2.0)  # Salinity hazard suppresses mineral fertilizer

        # 3. Candidate Retrieval & Physiological Hard Gate
        candidate_ids = self.get_candidate_crops_for_aer(aer_props)
        accepted_crops, rejected_crops = self.physio_gate.filter_candidate_crops(
            candidate_ids, ph, ec, drainage
        )

        accepted_ids = [c["crop_id"] for c in accepted_crops]

        # 4. ML & Agronomic Scoring
        scored_crops = self.ml_scorer.score_crops(
            accepted_ids, n, p, k, ph, temp, humidity, rainfall
        )

        # 5. Economic Prioritization
        ranked_economic = self.economic_prioritizer.prioritize_crops(
            scored_crops, district, season, field_size, water_regime, ph, ec
        )

        # 6. Build Final Crop Recommendations
        recommendations = []
        rank_idx = 1
        for item in ranked_economic[:5]:  # Top 5 crops
            crop_id = item["crop_id"]
            c_dict = self.crop_dict.get(crop_id, {})
            names = TrilingualCropNames(
                english=c_dict.get("name_en", crop_id.replace("_", " ").title()),
                sinhala=c_dict.get("name_si"),
                tamil=c_dict.get("name_ta")
            )

            # Prescription
            presc_data = self.fertilizer_calc.calculate_prescription(
                crop_id, n, p, k, field_size, suppress_fertilizer=suppress_fert
            )
            stages = [
                FertilizerStage(
                    stage_name=s["stage_name"],
                    timing=s["timing"],
                    urea_kg=s["urea_kg"],
                    tsp_kg=s["tsp_kg"],
                    mop_kg=s["mop_kg"],
                    zinc_sulphate_kg=s["zinc_sulphate_kg"],
                    instructions=s["instructions"]
                )
                for s in presc_data.get("application_schedule", [])
            ]
            prescription = CommercialFertilizerPrescription(
                field_size_acres=field_size,
                total_requirements=presc_data.get("total_requirements", {}),
                application_schedule=stages
            )

            fin_proj = FinancialProjections(
                field_size_acres=field_size,
                expected_yield_kg_per_acre=item["financial_projections"]["expected_yield_kg_per_acre"],
                total_expected_yield_kg=item["financial_projections"]["total_expected_yield_kg"],
                farmgate_price_per_kg_lkr=item["financial_projections"]["farmgate_price_per_kg_lkr"],
                expected_gross_revenue_lkr=item["financial_projections"]["expected_gross_revenue_lkr"],
                estimated_production_cost_lkr=item["financial_projections"]["estimated_production_cost_lkr"],
                projected_net_profit_lkr=item["financial_projections"]["projected_net_profit_lkr"],
                profit_margin_pct=item["financial_projections"]["profit_margin_pct"],
                market_risk=item["financial_projections"]["market_risk"]
            )

            # Generate natural language "why this crop" reasons
            physio_spec = self.physio_limits.get(crop_id, {})
            reasons = self.explainability.generate_reasons(
                crop_id=crop_id,
                crop_name=names.english,
                ph_meas=ph,
                ec_meas=ec,
                zone_code=zone_code,
                zone_name=zone_name,
                district=district,
                season=season,
                compatibility_pct=item["agronomic_compatibility_pct"],
                financials=item["financial_projections"],
                physio_specs=physio_spec
            )

            recommendations.append(
                CropRecommendation(
                    rank=rank_idx,
                    crop_id=crop_id,
                    names=names,
                    category=c_dict.get("category", "Field Crop"),
                    composite_rank_index=item["composite_rank_index"],
                    agronomic_compatibility_pct=item["agronomic_compatibility_pct"],
                    economic_profitability_score=item["economic_profitability_score"],
                    financial_projections=fin_proj,
                    why_this_crop=reasons,
                    in_season_fertilizer_prescription=prescription
                )
            )
            rank_idx += 1

        # Rejection ledger
        rejections = [
            RejectedCropRecord(
                crop_id=r["crop_id"],
                name_en=r["name_en"],
                rejection_reasons=r["rejection_reasons"]
            )
            for r in rejected_crops
        ]

        rej_summary = RejectedCropsSummary(
            total_evaluated=len(candidate_ids),
            total_accepted=len(accepted_ids),
            total_rejected=len(rejected_crops),
            rejections=rejections
        )

        return RecommendationResponse(
            request_id=req_id,
            status="SUCCESS",
            timestamp=timestamp,
            spatial_context=spatial_ctx,
            soil_health_diagnostic=soil_health,
            recommendations=recommendations,
            rejected_crops_summary=rej_summary
        )

    def run_soil_diagnosis(self, req: SoilDiagnosisRequest) -> SoilDiagnosisResponse:
        timestamp = datetime.utcnow().isoformat() + "Z"
        ph = req.soil_telemetry.ph
        ec = req.soil_telemetry.ec_ds_m

        ph_status, salinity_status, alerts_raw, def_flags = self.physio_gate.evaluate_soil_health(ph, ec)
        remediation_alerts = [
            SoilRemediationAlert(
                hazard_type=a["hazard_type"],
                diagnostic=a["diagnostic"],
                recommended_action=a["recommended_action"]
            )
            for a in alerts_raw
        ]

        if req.soil_telemetry.nitrogen_ppm < 40.0:
            def_flags.append("NITROGEN_DEFICIENT")
        if req.soil_telemetry.phosphorus_ppm < 10.0:
            def_flags.append("PHOSPHORUS_DEFICIENT")
        if req.soil_telemetry.potassium_ppm < 60.0:
            def_flags.append("POTASSIUM_DEFICIENT")

        soil_health = SoilHealthDiagnostic(
            measured_ph=ph,
            measured_ec_ds_m=ec,
            ph_status=ph_status,
            salinity_status=salinity_status,
            deficiency_flags=def_flags,
            remediation_alerts=remediation_alerts
        )

        spatial_ctx = None
        if req.location:
            lat = req.location.latitude
            lon = req.location.longitude
            aer_props = self.spatial_resolver.resolve_gps(lat, lon)
            if not aer_props and req.location.district_fallback:
                aer_props = self.spatial_resolver.resolve_by_admin(
                    req.location.district_fallback, req.location.gnd_fallback
                )
            if aer_props:
                district = self.spatial_resolver.get_district_for_coords(lat, lon, req.location.district_fallback)
                spatial_ctx = SpatialContext(
                    zone_code=aer_props.get("zone_code", "DL1b"),
                    zone_name=aer_props.get("zone_name", "Dry Zone Low Country"),
                    district=district,
                    climatic_zone=aer_props.get("climatic_zone", "DRY ZONE"),
                    elevation_zone=aer_props.get("elevation_zone", "LOW COUNTRY"),
                    soil_type=aer_props.get("soil_type", "Reddish Brown Earths"),
                    terrain=aer_props.get("terrain", "Undulating"),
                    active_season=self.spatial_resolver.determine_season("auto"),
                    rainfall_expectancy=aer_props.get("rainfall_expectancy_mm", ">900 mm")
                )

        return SoilDiagnosisResponse(
            status="SUCCESS",
            timestamp=timestamp,
            spatial_context=spatial_ctx,
            soil_health_diagnostic=soil_health
        )
