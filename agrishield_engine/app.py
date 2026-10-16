"""
app.py
AgriShield Decision Support System - FastAPI Application Entrypoint.
Exposes endpoints for hardware probe telemetry ingestion, soil diagnostics,
crop recommendations, and explainable decision support.
"""

from typing import Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from agrishield_engine.schemas import (
    RecommendationRequest,
    RecommendationResponse,
    SoilDiagnosisRequest,
    SoilDiagnosisResponse,
    NutritionWaterRequest,
    NutritionWaterResponse,
)
from agrishield_engine.core.pipeline import RecommendationPipeline
from agrishield_engine.config import API_HOST, API_PORT

# Global pipeline instance
pipeline: Optional[RecommendationPipeline] = None


def get_pipeline() -> RecommendationPipeline:
    global pipeline
    if pipeline is None:
        pipeline = RecommendationPipeline()
    return pipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[*] Starting AgriShield Decision Engine Server...")
    get_pipeline()
    yield
    print("[*] Shutting down AgriShield Server...")


app = FastAPI(
    title="AgriShield Decision Support System API",
    description="Precision Agriculture IoT Soil Telemetry & Crop Recommendation Engine for Sri Lanka",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend / mobile edge app integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "HEALTHY",
        "service": "AgriShield Recommendation Engine",
        "version": "1.0.0"
    }


@app.post(
    "/api/v1/recommend",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Recommendations"],
    summary="Generate explainable crop recommendations from soil probe telemetry",
    description="Ingests hardware probe GPS, soil chemistry (pH, EC, N, P, K), moisture, and optional ambient telemetry. Returns top ranked crops, 'Why this crop' explanations, exact staged fertilizer prescriptions in kg and 50 kg sacks, and a rejection ledger."
)
async def recommend_crops(request: RecommendationRequest):
    try:
        pipe = get_pipeline()
        response = pipe.run_recommendation(request)
        return response
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference pipeline execution error: {str(e)}"
        )


@app.post(
    "/api/v1/diagnose-soil",
    response_model=SoilDiagnosisResponse,
    status_code=status.HTTP_200_OK,
    tags=["Diagnostics"],
    summary="Fast soil health and toxicity interlock evaluation",
    description="Evaluates measured soil pH, EC, and NPK against national critical limits without running full crop ranking. Flags acidity (lime/dolomite needed) and salinity hazards."
)
async def diagnose_soil(request: SoilDiagnosisRequest):
    try:
        pipe = get_pipeline()
        response = pipe.run_soil_diagnosis(request)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Soil diagnostic execution error: {str(e)}"
        )


@app.post(
    "/api/v1/nutrition-water-treatment",
    response_model=NutritionWaterResponse,
    status_code=status.HTTP_200_OK,
    tags=["In-Season Nutrition & Water"],
    summary="In-season crop nutrition, soil health remediation, and water treatment recommendations",
    description="Ingests hardware probe telemetry (pH, EC, moisture, NPK, environmental conditions) along with current crop, growth stage, and landholding. Runs SRICANSOL physical profiling, ML water treatment diagnostic, hydrological irrigation deficit calculation, and audited DOA/RRDI/HORDI staged fertilizer split scheduling in 50 kg sacks, retail kg, and perch grams."
)
async def recommend_nutrition_and_water(request: NutritionWaterRequest):
    try:
        pipe = get_pipeline()
        response = pipe.run_nutrition_and_water_treatment(request)
        return response
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Nutrition and water treatment execution error: {str(e)}"
        )


@app.get("/api/v1/crops", tags=["Metadata"], summary="Catalog of supported crops")
async def list_crops():
    pipe = get_pipeline()
    return {
        "total_crops": len(pipe.crop_dict),
        "crops": pipe.crop_dict
    }


@app.get("/api/v1/zones", tags=["Metadata"], summary="List of 46 Agro-Ecological Regions")
async def list_zones():
    pipe = get_pipeline()
    return {
        "total_zones": len(pipe.spatial_resolver.aer_summary),
        "zones": pipe.spatial_resolver.aer_summary
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("agrishield_engine.app:app", host=API_HOST, port=API_PORT, reload=True)
