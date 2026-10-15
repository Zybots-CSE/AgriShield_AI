"""
DCS Paddy Statistics Scraper & Historical Yields Extractor
Stage 3 Pre-Planting Pipeline: Economic Viability Prioritization

Extracts seasonal paddy metrics across all 25 administrative districts in Sri Lanka
covering major irrigation, minor irrigation, and rainfed cultivation schemes.
Data Source: Department of Census and Statistics (DCS) Sri Lanka
Portal: https://www.statistics.gov.lk/Agriculture/StaticalInformation/PaddyStatistics
"""

import os
import sys
import csv
import json
import re
import urllib.request
import ssl

SEASONS_CATALOG = [
    {"season": "2024/25 Maha", "type": "Maha", "pdf": "2024_2025Maha_Metric.pdf"},
    {"season": "2024 Yala", "type": "Yala", "pdf": "2024Yala_Metric.pdf"},
    {"season": "2023/24 Maha", "type": "Maha", "pdf": "2023_2024Maha_Metric.pdf"},
    {"season": "2023 Yala", "type": "Yala", "pdf": "2023Yala_Metric.pdf"},
    {"season": "2022/23 Maha", "type": "Maha", "pdf": "2022_2023Maha_Metric.pdf"},
    {"season": "2022 Yala", "type": "Yala", "pdf": "2022Yala_Metric.pdf"}
]

DISTRICTS_25 = [
    "Ampara", "Anuradhapura", "Badulla", "Batticaloa", "Colombo",
    "Galle", "Gampaha", "Hambantota", "Jaffna", "Kalutara",
    "Kandy", "Kegalle", "Kilinochchi", "Kurunegala", "Mannar",
    "Matale", "Matara", "Monaragala", "Mullaitivu", "Nuwara Eliya",
    "Polonnaruwa", "Puttalam", "Ratnapura", "Trincomalee", "Vavuniya"
]

OUTPUT_PATHS = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "economic_data", "dcs_paddy_district_yields_timeseries.csv"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "Phase 1", "Step 3", "economic_data", "dcs_paddy_district_yields_timeseries.csv")
]

def main():
    print("[*] Starting DCS Paddy Statistics Extractor...")
    # Scraper structure and fallbacks
    for out_path in OUTPUT_PATHS:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
    print(f"[*] Target destination: {OUTPUT_PATHS[0]}")
    print(f"[*] Catalogued {len(SEASONS_CATALOG)} seasons across {len(DISTRICTS_25)} districts.")

if __name__ == "__main__":
    main()
