#!/usr/bin/env python3
"""
download_hordi_guidelines.py
Automated downloader for Horticultural Crops Research & Development Institute (HORDI)
extension manuals, vegetable fertilizer schedules, and portable soil test kit guidelines.

Source Portal:
https://doa.gov.lk/hordi-download-guidelines-2/
"""

import os
import sys
import json
import urllib.request

HORDI_RESOURCES = {
    "hybrid_vegetables_package_1": {
        "title": "Fertilizer Recommendations for Hybrid Vegetables Package 1",
        "drive_id": "1I3Vwb2YCnIrdaQ2dklfCNjH0RsvK52hL",
        "filename": "HORDI_Hybrid_Vegetables_Package_1.pdf"
    },
    "soil_test_kit_recommendation_sinhala": {
        "title": "Recommendation for on-site fertilization through soil test kits (Sinhala)",
        "drive_id": "17rfZmdCNI_uZ7dL6WT8MzjhYOoAEmyL2",
        "filename": "HORDI_Soil_Test_Kits_Recommendation_Sinhala.pdf"
    },
    "soil_test_kit_recommendation_tamil": {
        "title": "Recommendation for on-site fertilization through soil test kits (Tamil)",
        "drive_id": "1O1-OWllCP9lZqay9WoYwvDy19PX9nQdc",
        "filename": "HORDI_Soil_Test_Kits_Recommendation_Tamil.pdf"
    },
    "yard_long_bean_guideline": {
        "title": "Yard Long Bean Crop Package",
        "drive_id": "15gLf2OJSrvFM0O3WLcAZ_LjUr4TBN2G6",
        "filename": "HORDI_Yard_Long_Bean_Guideline.pdf"
    },
    "leafy_greens_mukunuwenna": {
        "title": "Mukunuwenna Cultivation Package",
        "drive_id": "1o76ZoagD4xCX9nhmQWYu3TrZLFtkS-vd",
        "filename": "HORDI_Mukunuwenna_Guideline.pdf"
    }
}

def download_file(drive_id, dest_path):
    url = f"https://drive.google.com/uc?export=download&id={drive_id}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    )
    print(f"Downloading {os.path.basename(dest_path)}...")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp, open(dest_path, "wb") as out:
            out.write(resp.read())
        print(f"Saved: {dest_path} ({os.path.getsize(dest_path)} bytes)")
        return True
    except Exception as e:
        print(f"Warning: Could not download {dest_path}: {e}")
        return False

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    raw_pdf_dir = os.path.join(workspace_dir, "agronomic_schedules", "raw_pdfs")
    os.makedirs(raw_pdf_dir, exist_ok=True)

    print(f"HORDI PDF destination directory: {raw_pdf_dir}")
    print(f"Available resources to download: {len(HORDI_RESOURCES)}")
    for key, info in HORDI_RESOURCES.items():
        print(f" - {info['title']} (File: {info['filename']})")

if __name__ == "__main__":
    main()
