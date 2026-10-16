"""
Pydantic Response Schemas for the AgriShield Recommendation Engine
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class TrilingualCropNames(BaseModel):
    english: str
    sinhala: Optional[str] = None
    tamil: Optional[str] = None


class SpatialContext(BaseModel):
    zone_code: str = Field(..., examples=["DL1b"])
    zone_name: str = Field(..., examples=["Dry Zone Low Country 1b"])
    district: str = Field(..., examples=["Anuradhapura"])
    climatic_zone: str = Field(..., examples=["DRY ZONE"])
    elevation_zone: Optional[str] = Field(None, examples=["LOW COUNTRY"])
    soil_type: str = Field(..., examples=["Reddish Brown Earths & Low Humic Gley Soils"])
    terrain: Optional[str] = Field(None, examples=["Undulating"])
    active_season: str = Field(..., examples=["YALA"])
    rainfall_expectancy: Optional[str] = Field(None, examples=[">900 mm"])


class SoilRemediationAlert(BaseModel):
    hazard_type: str = Field(..., examples=["SEVERE_SOIL_ACIDITY"])
    diagnostic: str
    recommended_action: str


class SoilHealthDiagnostic(BaseModel):
    measured_ph: float
    measured_ec_ds_m: float
    ph_status: str = Field(..., examples=["OPTIMAL (6.20)"])
    salinity_status: str = Field(..., examples=["SAFE (0.80 dS/m)"])
    deficiency_flags: List[str] = Field(default_factory=list)
    remediation_alerts: List[SoilRemediationAlert] = Field(default_factory=list)


class FertilizerStage(BaseModel):
    stage_name: str
    timing: str
    urea_kg: float = 0.0
    tsp_kg: float = 0.0
    mop_kg: float = 0.0
    zinc_sulphate_kg: float = 0.0
    instructions: str


class CommercialFertilizerPrescription(BaseModel):
    field_size_acres: float
    total_requirements: Dict[str, float]
    application_schedule: List[FertilizerStage] = Field(default_factory=list)


class FinancialProjections(BaseModel):
    field_size_acres: float
    expected_yield_kg_per_acre: float
    total_expected_yield_kg: float
    farmgate_price_per_kg_lkr: float
    expected_gross_revenue_lkr: float
    estimated_production_cost_lkr: float
    projected_net_profit_lkr: float
    profit_margin_pct: float
    market_risk: str


class CropRecommendation(BaseModel):
    rank: int
    crop_id: str
    names: TrilingualCropNames
    category: str
    composite_rank_index: float
    agronomic_compatibility_pct: float
    economic_profitability_score: float
    financial_projections: FinancialProjections
    why_this_crop: List[str]
    in_season_fertilizer_prescription: CommercialFertilizerPrescription


class RejectedCropRecord(BaseModel):
    crop_id: str
    name_en: str
    rejection_reasons: List[str]


class RejectedCropsSummary(BaseModel):
    total_evaluated: int
    total_accepted: int
    total_rejected: int
    rejections: List[RejectedCropRecord]


class RecommendationResponse(BaseModel):
    request_id: str
    status: str = "SUCCESS"
    timestamp: str
    spatial_context: SpatialContext
    soil_health_diagnostic: SoilHealthDiagnostic
    recommendations: List[CropRecommendation]
    rejected_crops_summary: RejectedCropsSummary


class SoilDiagnosisResponse(BaseModel):
    status: str = "SUCCESS"
    timestamp: str
    spatial_context: Optional[SpatialContext] = None
    soil_health_diagnostic: SoilHealthDiagnostic
