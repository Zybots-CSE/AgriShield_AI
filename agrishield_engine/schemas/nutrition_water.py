"""
nutrition_water.py
Pydantic Request & Response Schemas for AgriShield Track 2:
In-Season Nutrition, Soil Health & Water Treatment Recommendation System.
"""

from typing import Optional, List, Dict, Literal, Any
from pydantic import BaseModel, Field


class CropContextInput(BaseModel):
    crop_name: str = Field(..., description="Crop name (e.g. 'Paddy (Rice)', 'Tomato', 'Potato')", examples=["Paddy (Rice)"])
    variety_lifespan: Optional[str] = Field("For 3 1/2 Month", description="Varietal duration (e.g. 'For 3 Month', 'For 3 1/2 Month', 'For 4 Month')", examples=["For 3 1/2 Month"])
    growth_stage: Optional[str] = Field(None, description="Optional current phenological stage name (e.g. 'Basal', '2 Weeks', '4 Weeks', 'Heading')", examples=["4 Weeks"])
    days_after_establishment: Optional[float] = Field(None, description="Days elapsed since planting/establishment", ge=0.0, le=365.0, examples=[28.0])
    water_regime: Literal["irrigated", "rainfed"] = Field("irrigated", description="Water management regime")
    field_size_acres: float = Field(1.0, description="Farmer landholding in acres", gt=0.0, le=500.0, examples=[2.5])
    field_size_perches: Optional[float] = Field(None, description="Optional landholding in Sri Lankan perches (1 acre = 160 perches)", gt=0.0, le=80000.0, examples=[400.0])


class InSeasonSoilTelemetry(BaseModel):
    ph: float = Field(..., description="Soil reaction (pH value)", ge=3.0, le=10.0, examples=[6.2])
    ec_ds_m: float = Field(..., description="Electrical Conductivity in dS/m", ge=0.0, le=20.0, examples=[0.45])
    moisture_pct: float = Field(..., description="Volumetric soil moisture percentage from capacitance/FDR probe", ge=0.0, le=100.0, examples=[72.0])
    nitrogen_ppm: Optional[float] = Field(50.0, description="Available Soil Nitrogen in mg/kg or index", ge=0.0, le=300.0, examples=[45.0])
    olsen_p_ppm: Optional[float] = Field(12.0, description="Available Olsen Phosphorus in mg/kg", ge=0.0, le=300.0, examples=[8.5])
    exch_k_ppm: Optional[float] = Field(70.0, description="Exchangeable Potassium in mg/kg", ge=0.0, le=500.0, examples=[55.0])
    zinc_ppm: Optional[float] = Field(1.2, description="Available Zinc in mg/kg", ge=0.0, le=50.0, examples=[0.8])


class IrrigationWaterTelemetry(BaseModel):
    water_ec_ds_m: Optional[float] = Field(None, description="Irrigation water EC in dS/m", ge=0.0, le=10.0, examples=[0.5])
    water_ph: Optional[float] = Field(None, description="Irrigation water pH", ge=3.0, le=10.0, examples=[7.0])


class NutritionWaterRequest(BaseModel):
    device_id: Optional[str] = Field("PROBE-INSEASON-001", description="Hardware probe serial identifier")
    location: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Location coordinates or district/GN names", examples=[{"latitude": 8.3114, "longitude": 80.4037, "district_fallback": "Anuradhapura"}])
    crop_context: CropContextInput
    soil_telemetry: InSeasonSoilTelemetry
    environmental_telemetry: Optional[Dict[str, Optional[float]]] = Field(
        default_factory=lambda: {"temperature_c": 29.0, "relative_humidity_pct": 75.0, "rainfall_recent_mm": 10.0}
    )
    irrigation_water_telemetry: Optional[IrrigationWaterTelemetry] = None


class SoilPhysicalProfile(BaseModel):
    district: str
    agro_ecological_region: str
    great_soil_group: str
    textural_class: str
    bulk_density_g_cm3: float
    field_capacity_pct: float
    permanent_wilting_point_pct: float
    available_water_capacity_pct: float
    sensor_capacitance_offset: float


class ChemicalRemediation(BaseModel):
    acidity_hazard: bool
    salinity_hazard: bool
    prescribed_lime_or_dolomite_kg: float
    leaching_fraction: float
    flushing_guidance: Optional[str] = None
    amendment_instructions: Optional[str] = None


class IrrigationPrescription(BaseModel):
    water_stress_status: str
    current_volumetric_moisture_pct: float
    moisture_depletion_pct: float
    net_irrigation_depth_mm: float
    required_water_volume_liters: float
    liters_per_perch: float
    estimated_drip_run_minutes: float
    irrigation_guidance: str


class WaterTreatmentAdvisory(BaseModel):
    treatment_classification: str
    model_confidence_pct: float
    chemical_remediation: ChemicalRemediation
    irrigation_prescription: IrrigationPrescription
    drainage_and_flood_alerts: List[str]


class StagedFertilizerEvent(BaseModel):
    stage_name: str
    timing_description: str
    timing_days_after_establishment: Optional[float] = None
    urea_kg: float = 0.0
    tsp_kg: float = 0.0
    mop_kg: float = 0.0
    znso4_kg: float = 0.0
    urea_perch_g: float = 0.0
    tsp_perch_g: float = 0.0
    mop_perch_g: float = 0.0
    znso4_perch_g: float = 0.0
    instructions: str


class FertilizerProcurementSummary(BaseModel):
    total_urea_kg: float
    total_tsp_kg: float
    total_mop_kg: float
    total_znso4_kg: float
    urea_50kg_sacks: int
    tsp_50kg_sacks: int
    mop_50kg_sacks: int


class InSeasonNutritionPrescription(BaseModel):
    crop_name: str
    package_id: str
    field_acres: float
    field_perches: float
    current_stage_identified: str
    current_stage_prescription: StagedFertilizerEvent
    seasonal_schedule: List[StagedFertilizerEvent]
    procurement_summary: FertilizerProcurementSummary
    telemetry_calibration_multipliers: Dict[str, float]
    safety_interlock_alerts: List[str]
    farmer_guidance_notes: List[str]


class NutritionWaterResponse(BaseModel):
    request_id: str
    status: str
    timestamp: str
    soil_physical_profile: SoilPhysicalProfile
    water_treatment_advisory: WaterTreatmentAdvisory
    nutrition_prescription: InSeasonNutritionPrescription
