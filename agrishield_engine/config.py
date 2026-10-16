"""
AgriShield Decision Support System - Configuration Module
Resolves paths to Phase 1 spatial, administrative, physiological, ML, and economic datasets.
"""

import os
from pathlib import Path

# Base workspace directory
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

# Phase 1 Data Directories
DATA_DIR = WORKSPACE_ROOT / "Data" / "Phase 1"
STEP1_DIR = DATA_DIR / "Step 1"
STEP2_DIR = DATA_DIR / "Step 2"
STEP3_DIR = DATA_DIR / "Step 3"

# Step 1 Datasets
NRMC_GEOJSON_PATH = STEP1_DIR / "spatial" / "nrmc_aer_boundaries.geojson"
AER_SUMMARY_PATH = STEP1_DIR / "spatial" / "aer_summary.json"
SQLITE_DB_PATH = STEP1_DIR / "administrative" / "srilanka_agri_admin_lookup.sqlite"
GND_MAPPING_CSV = STEP1_DIR / "administrative" / "srilanka_gnd_soil_aer_mapping.csv"
CROP_PHYSIOLOGICAL_JSON = STEP1_DIR / "physiological" / "crop_physiological_limits.json"
CROP_DICTIONARY_JSON = STEP1_DIR / "physiological" / "crop_dictionary.json"

# Step 2 Datasets & Models
ML_TRAINING_CSV = STEP2_DIR / "ml_training" / "crop_recommendation_kaggle.csv"
SRILANKA_CROP_BENCHMARKS_CSV = STEP2_DIR / "ml_training" / "srilankan_crop_nutrient_benchmarks.csv"
SOIL_SURVEY_POINTS_CSV = STEP2_DIR / "national_soil_survey" / "srilanka_soil_fertility_2856_points.csv"
DISTRICT_SOIL_BASELINES_JSON = STEP2_DIR / "national_soil_survey" / "district_soil_fertility_baselines.json"
SOIL_CRITICAL_LIMITS_JSON = STEP2_DIR / "national_soil_survey" / "soil_critical_deficiency_limits.json"
RRDI_RICE_SCHEDULES_JSON = STEP2_DIR / "agronomic_schedules" / "rrdi_rice_fertilizer_schedules.json"
HORDI_VEGETABLE_MATRICES_JSON = STEP2_DIR / "agronomic_schedules" / "hordi_vegetable_nutrient_matrices.json"

# Step 3 Datasets
PADDY_DISTRICT_YIELDS_CSV = STEP3_DIR / "economic_data" / "dcs_paddy_district_yields_timeseries.csv"
HIGHLAND_CROPS_CSV = STEP3_DIR / "economic_data" / "dcs_highland_crops_production.csv"
FARMGATE_PRICES_CSV = STEP3_DIR / "economic_data" / "dcs_farmgate_producer_prices.csv"
CROP_COST_BENCHMARKS_JSON = STEP3_DIR / "economic_data" / "crop_cultivation_cost_benchmarks.json"
DISTRICT_CROP_RETURNS_JSON = STEP3_DIR / "economic_data" / "district_seasonal_crop_returns.json"

# Trained ML Model Paths
MODELS_DIR = WORKSPACE_ROOT / "agrishield_engine" / "models"
RANDOM_FOREST_MODEL_PATH = MODELS_DIR / "random_forest_crop.joblib"
LABEL_ENCODER_PATH = MODELS_DIR / "crop_label_encoder.joblib"

# Server configuration
API_HOST = os.getenv("AGRISHIELD_HOST", "0.0.0.0")
API_PORT = int(os.getenv("AGRISHIELD_PORT", "8000"))
