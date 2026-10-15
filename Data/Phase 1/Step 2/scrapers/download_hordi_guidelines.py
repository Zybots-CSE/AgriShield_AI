#!/usr/bin/env python3
"""
download_hordi_guidelines.py
Automated downloader for Horticultural Crops Research & Development Institute (HORDI)
and Rice Research & Development Institute (RRDI) extension manuals, vegetable fertilizer
schedules, portable soil test kit guidelines, and national soil survey literature.

Target URLs and Drive IDs extracted from:
- https://doa.gov.lk/hordi-download-guidelines-2/
- https://doa.gov.lk/soil-fertility-map/
"""

import os
import sys
import urllib.request
import shutil

HORDI_RESOURCES = {
    "HORDI_Hybrid_Vegetables_Package_1.pdf": {
        "title": "Fertilizer Recommendations for Hybrid Vegetables Package 1",
        "drive_id": "1I3Vwb2YCnIrdaQ2dklfCNjH0RsvK52hL",
        "folder": "agronomic_schedules/raw_pdfs"
    },
    "HORDI_Soil_Test_Kits_Recommendation_Sinhala.pdf": {
        "title": "Recommendation for on-site fertilization through soil test kits (Sinhala)",
        "drive_id": "17rfZmdCNI_uZ7dL6WT8MzjhYOoAEmyL2",
        "folder": "agronomic_schedules/raw_pdfs"
    },
    "HORDI_Soil_Test_Kits_Recommendation_Tamil.pdf": {
        "title": "Recommendation for on-site fertilization through soil test kits (Tamil)",
        "drive_id": "1O1-OWllCP9lZqay9WoYwvDy19PX9nQdc",
        "folder": "agronomic_schedules/raw_pdfs"
    },
    "HORDI_Yard_Long_Bean_Guideline.pdf": {
        "title": "Yard Long Bean Crop Package",
        "drive_id": "15gLf2OJSrvFM0O3WLcAZ_LjUr4TBN2G6",
        "folder": "agronomic_schedules/raw_pdfs"
    },
    "HORDI_Mukunuwenna_Guideline.pdf": {
        "title": "Mukunuwenna Cultivation Package",
        "drive_id": "1o76ZoagD4xCX9nhmQWYu3TrZLFtkS-vd",
        "folder": "agronomic_schedules/raw_pdfs"
    },
    "HORDI_Gotukola_Guideline.pdf": {
        "title": "Gotukola Cultivation Package",
        "drive_id": "18JTgapBAekzIA1g-odcgXXMsF7pEbGr0",
        "folder": "agronomic_schedules/raw_pdfs"
    },
    "RRDI_Fertilizer_Recommendation_Booklet_2013.pdf": {
        "title": "RRDI 2013 Fertilizer Recommendation Booklet",
        "drive_id": "1_3IzlrVF10Av2mlhrGlobinCuXOQDsTr",
        "folder": "agronomic_schedules/raw_pdfs"
    }
}

DOA_LITERATURE_RESOURCES = {
    "Critical_values_reported_in_the_literature.pdf": {
        "title": "Critical Values Reported in Literature (DOA 2023)",
        "url": "https://doa.gov.lk/wp-content/uploads/2023/02/Critical-values-reported-in-the-literature-1.pdf",
        "folder": "national_soil_survey/literature_pdfs"
    },
    "Distribution_of_elements_in_soil_samples_collected.pdf": {
        "title": "Distribution of Elements in Rice Soil Samples Collected",
        "url": "https://doa.gov.lk/wp-content/uploads/2023/03/Distribution-of-elements-in-soil-samples-collected.pdf",
        "folder": "national_soil_survey/literature_pdfs"
    },
    "Information_for_the_users.pdf": {
        "title": "Soil Fertility Maps Information for Users",
        "url": "https://doa.gov.lk/wp-content/uploads/2023/02/Information-for-the-users.pdf",
        "folder": "national_soil_survey/literature_pdfs"
    }
}

def download_file(url, dest_path):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    req = urllib.request.Request(url, headers=headers)
    print(f"Downloading {os.path.basename(dest_path)}...")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp, open(dest_path, "wb") as out:
            shutil.copyfileobj(resp, out)
        size = os.path.getsize(dest_path)
        print(f"  Success: {dest_path} ({size:,} bytes)")
        return True
    except Exception as e:
        print(f"  Warning: Could not download {dest_path}: {e}")
        return False

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    phase1_step2_dir = os.path.join(workspace_dir, "Phase 1", "Step 2")

    print("=== Downloading Google Drive Resources (HORDI & RRDI) ===")
    for filename, info in HORDI_RESOURCES.items():
        dest1 = os.path.join(workspace_dir, info["folder"], filename)
        dest2 = os.path.join(phase1_step2_dir, info["folder"], filename)
        os.makedirs(os.path.dirname(dest1), exist_ok=True)
        os.makedirs(os.path.dirname(dest2), exist_ok=True)

        if os.path.exists(dest1) and os.path.getsize(dest1) > 10000:
            print(f"  Already cached: {filename} ({os.path.getsize(dest1):,} bytes)")
            if not os.path.exists(dest2):
                shutil.copy2(dest1, dest2)
            continue

        url = f"https://drive.google.com/uc?export=download&id={info['drive_id']}"
        success = download_file(url, dest1)
        if success and os.path.exists(dest1):
            shutil.copy2(dest1, dest2)

    print("\n=== Downloading DOA Soil Survey Literature PDFs ===")
    for filename, info in DOA_LITERATURE_RESOURCES.items():
        dest1 = os.path.join(workspace_dir, info["folder"], filename)
        dest2 = os.path.join(phase1_step2_dir, info["folder"], filename)
        os.makedirs(os.path.dirname(dest1), exist_ok=True)
        os.makedirs(os.path.dirname(dest2), exist_ok=True)

        if os.path.exists(dest1) and os.path.getsize(dest1) > 1000:
            print(f"  Already cached: {filename} ({os.path.getsize(dest1):,} bytes)")
            if not os.path.exists(dest2):
                shutil.copy2(dest1, dest2)
            continue

        success = download_file(info["url"], dest1)
        if success and os.path.exists(dest1):
            shutil.copy2(dest1, dest2)

    print("\nHORDI & DOA literature acquisition completed.")

if __name__ == "__main__":
    main()
