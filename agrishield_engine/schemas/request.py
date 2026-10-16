"""
Pydantic Request Schemas for the AgriShield Recommendation Engine
"""

from typing import Optional, Literal
from pydantic import BaseModel, Field


class LocationInput(BaseModel):
    latitude: float = Field(..., description="WGS84 Latitude", ge=5.9, le=9.9, examples=[8.3114])
    longitude: float = Field(..., description="WGS84 Longitude", ge=79.6, le=81.9, examples=[80.4037])
    district_fallback: Optional[str] = Field(None, description="Optional administrative district fallback", examples=["Anuradhapura"])
    gnd_fallback: Optional[str] = Field(None, description="Optional Grama Niladhari Division name", examples=["Bogahayaya"])


class SoilTelemetryInput(BaseModel):
    ph: float = Field(..., description="Soil reaction (pH value)", ge=3.0, le=10.0, examples=[6.2])
    ec_ds_m: float = Field(..., description="Electrical Conductivity in dS/m", ge=0.0, le=20.0, examples=[0.8])
    moisture_pct: Optional[float] = Field(None, description="Volumetric soil moisture percentage", ge=0.0, le=100.0, examples=[28.5])
    drainage_condition: Literal["well_drained", "moderate", "poorly_drained"] = Field(
        "well_drained", description="Field drainage classification"
    )
    nitrogen_ppm: float = Field(..., description="Available Nitrogen in mg/kg or ratio index", ge=0.0, le=300.0, examples=[45.0])
    phosphorus_ppm: float = Field(..., description="Available Olsen Phosphorus in mg/kg", ge=0.0, le=300.0, examples=[12.0])
    potassium_ppm: float = Field(..., description="Exchangeable Potassium in mg/kg", ge=0.0, le=500.0, examples=[55.0])


class EnvironmentalTelemetryInput(BaseModel):
    temperature_c: Optional[float] = Field(None, description="Ambient temperature in Celsius", ge=5.0, le=45.0, examples=[29.5])
    relative_humidity_pct: Optional[float] = Field(None, description="Relative humidity in percentage", ge=10.0, le=100.0, examples=[72.0])
    rainfall_recent_mm: Optional[float] = Field(None, description="Recent rainfall or seasonal forecast in mm", ge=0.0, le=1000.0, examples=[25.0])


class FarmContextInput(BaseModel):
    field_size_acres: float = Field(1.0, description="Farmer landholding in acres", gt=0.0, le=500.0, examples=[2.0])
    water_regime: Literal["irrigated", "rainfed"] = Field("irrigated", description="Water availability scheme")
    target_season: Literal["auto", "maha", "yala"] = Field(
        "auto", description="Cultivation season ('auto' determines from system date)"
    )


class RecommendationRequest(BaseModel):
    device_id: Optional[str] = Field("PROBE-DEV-001", description="Unique hardware probe identifier")
    location: LocationInput
    soil_telemetry: SoilTelemetryInput
    environmental_telemetry: Optional[EnvironmentalTelemetryInput] = Field(default_factory=EnvironmentalTelemetryInput)
    farm_context: Optional[FarmContextInput] = Field(default_factory=FarmContextInput)


class SoilDiagnosisRequest(BaseModel):
    location: Optional[LocationInput] = None
    soil_telemetry: SoilTelemetryInput
