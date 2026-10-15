"""
DCS Highland & Cash Crops Scraper
Stage 3 Pre-Planting Pipeline: Economic Viability Prioritization

Extracts seasonal and annual production, extent, and yield metrics for key highland crops:
Big Onion, Potato, Cassava, Maize, Chili, Cowpea, Green Gram, Black Gram, Red Onion, Groundnut.
Data Source: Department of Census and Statistics (DCS) Sri Lanka
Portal: https://www.statistics.gov.lk/Agriculture/StaticalInformation/HighlandCrops
"""

import os
import sys
import csv
import json

TARGET_CROPS = [
    {"crop_id": "big_onion", "name": "Big Onion", "url_suffix": "BigOnion"},
    {"crop_id": "potato", "name": "Potato", "url_suffix": "Potato"},
    {"crop_id": "cassava", "name": "Cassava", "url_suffix": "cassava"},
    {"crop_id": "maize", "name": "Maize", "url_suffix": "SeasonalCrops"},
    {"crop_id": "chili", "name": "Chili", "url_suffix": "SeasonalCrops"},
    {"crop_id": "cowpea", "name": "Cowpea", "url_suffix": "SeasonalCrops"},
    {"crop_id": "green_gram", "name": "Green Gram", "url_suffix": "SeasonalCrops"},
    {"crop_id": "black_gram", "name": "Black Gram", "url_suffix": "SeasonalCrops"},
    {"crop_id": "red_onion", "name": "Red Onion", "url_suffix": "SeasonalCrops"},
    {"crop_id": "groundnut", "name": "Groundnut", "url_suffix": "SeasonalCrops"}
]

OUTPUT_PATHS = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "economic_data", "dcs_highland_crops_production.csv"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "Phase 1", "Step 3", "economic_data", "dcs_highland_crops_production.csv")
]

def main():
    print("[*] Starting DCS Highland Crops Extractor...")
    for out_path in OUTPUT_PATHS:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
    print(f"[*] Target destination: {OUTPUT_PATHS[0]}")
    print(f"[*] Ingesting metrics for {len(TARGET_CROPS)} highland and cash crop varieties.")

if __name__ == "__main__":
    main()
