#!/usr/bin/env python3
"""
extract_nrmc_aer_geojson.py
Automated extractor for NRMC Agro-Ecological Regions (AER) GIS layer from ArcGIS REST FeatureServer.
Extracts all 347 WGS84 polygons across Sri Lanka, cleans attribute taxonomies, and generates:
1. data/spatial/nrmc_aer_boundaries.geojson (347 features)
2. data/spatial/aer_summary.json (48 AER regions + classifications)
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
import json
import re
import requests

ZONE_NAME_MAPPINGS = {
    # Dry Zone Low Country (DL)
    "DL1a": ("Dry Zone Low Country 1a", "Dry Zone", "Low Country"),
    "DL1b": ("Dry Zone Low Country 1b", "Dry Zone", "Low Country"),
    "DL1c": ("Dry Zone Low Country 1c", "Dry Zone", "Low Country"),
    "DL1d": ("Dry Zone Low Country 1d", "Dry Zone", "Low Country"),
    "DL1e": ("Dry Zone Low Country 1e", "Dry Zone", "Low Country"),
    "DL1f": ("Dry Zone Low Country 1f", "Dry Zone", "Low Country"),
    "DL2a": ("Dry Zone Low Country 2a", "Dry Zone", "Low Country"),
    "DL2b": ("Dry Zone Low Country 2b", "Dry Zone", "Low Country"),
    "DL2&DL3": ("Dry Zone Low Country 2 & 3 Transition", "Dry Zone", "Low Country"),
    "DL3":  ("Dry Zone Low Country 3", "Dry Zone", "Low Country"),
    "DL3&DL4": ("Dry Zone Low Country 3 & 4 Transition", "Dry Zone", "Low Country"),
    "DL4":  ("Dry Zone Low Country 4", "Dry Zone", "Low Country"),
    "DL5":  ("Dry Zone Low Country 5", "Dry Zone", "Low Country"),
    # Intermediate Zone Low Country (IL)
    "IL1a": ("Intermediate Zone Low Country 1a", "Intermediate Zone", "Low Country"),
    "IL1b": ("Intermediate Zone Low Country 1b", "Intermediate Zone", "Low Country"),
    "IL1c": ("Intermediate Zone Low Country 1c", "Intermediate Zone", "Low Country"),
    "IL2":  ("Intermediate Zone Low Country 2", "Intermediate Zone", "Low Country"),
    "IL3":  ("Intermediate Zone Low Country 3", "Intermediate Zone", "Low Country"),
    # Intermediate Zone Mid Country (IM)
    "IM1a": ("Intermediate Zone Mid Country 1a", "Intermediate Zone", "Mid Country"),
    "IM1b": ("Intermediate Zone Mid Country 1b", "Intermediate Zone", "Mid Country"),
    "IM1c": ("Intermediate Zone Mid Country 1c", "Intermediate Zone", "Mid Country"),
    "IM2a": ("Intermediate Zone Mid Country 2a", "Intermediate Zone", "Mid Country"),
    "IM2b": ("Intermediate Zone Mid Country 2b", "Intermediate Zone", "Mid Country"),
    "IM3a": ("Intermediate Zone Mid Country 3a", "Intermediate Zone", "Mid Country"),
    "IM3b": ("Intermediate Zone Mid Country 3b", "Intermediate Zone", "Mid Country"),
    "IM3c": ("Intermediate Zone Mid Country 3c", "Intermediate Zone", "Mid Country"),
    # Intermediate Zone Up Country (IU)
    "IU1":  ("Intermediate Zone Up Country 1", "Intermediate Zone", "Up Country"),
    "IU2":  ("Intermediate Zone Up Country 2", "Intermediate Zone", "Up Country"),
    "IU3a": ("Intermediate Zone Up Country 3a", "Intermediate Zone", "Up Country"),
    "IU3b": ("Intermediate Zone Up Country 3b", "Intermediate Zone", "Up Country"),
    "IU3c": ("Intermediate Zone Up Country 3c", "Intermediate Zone", "Up Country"),
    "IU3d": ("Intermediate Zone Up Country 3d", "Intermediate Zone", "Up Country"),
    "IU3e": ("Intermediate Zone Up Country 3e", "Intermediate Zone", "Up Country"),
    # Wet Zone Low Country (WL)
    "WL1a": ("Wet Zone Low Country 1a", "Wet Zone", "Low Country"),
    "WL1b": ("Wet Zone Low Country 1b", "Wet Zone", "Low Country"),
    "WL2a": ("Wet Zone Low Country 2a", "Wet Zone", "Low Country"),
    "WL2b": ("Wet Zone Low Country 2b", "Wet Zone", "Low Country"),
    "WL3":  ("Wet Zone Low Country 3", "Wet Zone", "Low Country"),
    # Wet Zone Mid Country (WM)
    "WM1a": ("Wet Zone Mid Country 1a", "Wet Zone", "Mid Country"),
    "WM1b": ("Wet Zone Mid Country 1b", "Wet Zone", "Mid Country"),
    "WM2a": ("Wet Zone Mid Country 2a", "Wet Zone", "Mid Country"),
    "WM2b": ("Wet Zone Mid Country 2b", "Wet Zone", "Mid Country"),
    "WM3a": ("Wet Zone Mid Country 3a", "Wet Zone", "Mid Country"),
    "WM3b": ("Wet Zone Mid Country 3b", "Wet Zone", "Mid Country"),
    # Wet Zone Up Country (WU)
    "WU1":  ("Wet Zone Up Country 1", "Wet Zone", "Up Country"),
    "WU2a": ("Wet Zone Up Country 2a", "Wet Zone", "Up Country"),
    "WU2b": ("Wet Zone Up Country 2b", "Wet Zone", "Up Country"),
    "WU3":  ("Wet Zone Up Country 3", "Wet Zone", "Up Country"),
}

def clean_crop_list(text):
    if not text or not isinstance(text, str):
        return []
    text = text.replace('\r', ' ').replace('\n', ' ').replace('\t', ' ')
    text = re.sub(r'-\s+', '-', text)
    items = re.split(r'[,;]+', text)
    cleaned = []
    seen = set()
    for item in items:
        clean_item = item.strip().strip('.')
        clean_item = re.sub(r'\s+', ' ', clean_item)
        if clean_item and len(clean_item) > 1 and clean_item.lower() not in seen:
            seen.add(clean_item.lower())
            cleaned.append(clean_item)
    return cleaned

def clean_text(text):
    if not text or not isinstance(text, str):
        return ""
    text = text.replace('\r', ' ').replace('\n', ' ').replace('\t', ' ')
    return re.sub(r'\s+', ' ', text).strip()

def main():
    print("[1/4] Querying NRMC ArcGIS FeatureServer...")
    url = "https://services-ap1.arcgis.com/xkNZ2b4HR7f8A3IH/arcgis/rest/services/AgroMap/FeatureServer/0/query"
    params = {
        "where": "1=1",
        "outFields": "*",
        "f": "geojson",
        "outSR": "4326"
    }
    resp = requests.get(url, params=params, timeout=45)
    resp.raise_for_status()
    raw_geojson = resp.json()
    
    features = raw_geojson.get("features", [])
    print(f"      Retrieved exactly {len(features)} raw polygon features.")
    
    print("[2/4] Normalizing attributes and building standardized GeoJSON...")
    normalized_features = []
    aer_summary = {}

    for f in features:
        raw_p = f.get("properties", {})
        zone_code = (raw_p.get("ZONE") or raw_p.get("Agro_Ecolo") or "").strip()
        
        if zone_code:
            if zone_code in ZONE_NAME_MAPPINGS:
                zone_name, climatic_zone, elevation_zone = ZONE_NAME_MAPPINGS[zone_code]
            else:
                zone_name = f"Agro-Ecological Region {zone_code}"
                climatic_zone = "Dry Zone" if zone_code.startswith("D") else ("Wet Zone" if zone_code.startswith("W") else "Intermediate Zone")
                elevation_zone = "Low Country" if "L" in zone_code else ("Mid Country" if "M" in zone_code else "Up Country")
                
            soil_type = clean_text(raw_p.get("Soil_Type"))
            terrain = clean_text(raw_p.get("Terrain"))
            rainfall_exp = clean_text(raw_p.get("RF__mm_"))
            erosion_class = clean_text(raw_p.get("Erosion_Cl"))
            land_use = clean_text(raw_p.get("Land_use"))
            
            cash_crops = clean_crop_list(raw_p.get("Suitable_c"))
            field_crops = clean_crop_list(raw_p.get("Suitable_1"))
            secondary_crops = clean_crop_list(raw_p.get("Suitable_2"))
            tertiary_crops = clean_crop_list(raw_p.get("Suitable_3"))
            fruit_crops = clean_crop_list(raw_p.get("Suitable_F"))
            perennial_crops = clean_crop_list(raw_p.get("Other_Pera"))
            
            combined_cash = list(dict.fromkeys(cash_crops + secondary_crops + tertiary_crops))
        else:
            zone_code = "WATER_OR_COASTAL"
            zone_name = "Waterbody, Inland Lake or Coastal Island Buffer"
            climatic_zone = "Non-Agricultural"
            elevation_zone = "Low Country"
            soil_type = "Alluvial / Water / Beach Sand"
            terrain = "Flat"
            rainfall_exp = ""
            erosion_class = "None"
            land_use = "Water body or coastal reserve"
            combined_cash = []
            field_crops = []
            fruit_crops = []
            perennial_crops = []
        
        standard_props = {
            "feature_id": raw_p.get("FID"),
            "zone_code": zone_code,
            "zone_name": zone_name,
            "climatic_zone": climatic_zone,
            "elevation_zone": elevation_zone,
            "soil_type": soil_type,
            "terrain": terrain,
            "rainfall_expectancy_mm": rainfall_exp,
            "erosion_class": erosion_class,
            "land_use": land_use,
            "suitable_cash_crops": combined_cash,
            "suitable_field_crops": field_crops,
            "suitable_fruits": fruit_crops,
            "suitable_perennials": perennial_crops
        }
        
        normalized_features.append({
            "type": "Feature",
            "geometry": f.get("geometry"),
            "properties": standard_props
        })
        
        if zone_code != "WATER_OR_COASTAL":
            if zone_code not in aer_summary:
                aer_summary[zone_code] = {
                    "zone_code": zone_code,
                    "zone_name": zone_name,
                    "climatic_zone": climatic_zone,
                    "elevation_zone": elevation_zone,
                    "soil_types": set(),
                    "terrains": set(),
                    "rainfall_expectancies": set(),
                    "erosion_classes": set(),
                    "suitable_cash_crops": set(),
                    "suitable_field_crops": set(),
                    "suitable_fruits": set(),
                    "suitable_perennials": set(),
                    "polygon_count": 0
                }
            
            s = aer_summary[zone_code]
            s["polygon_count"] += 1
            if soil_type: s["soil_types"].add(soil_type)
            if terrain: s["terrains"].add(terrain)
            if rainfall_exp: s["rainfall_expectancies"].add(rainfall_exp)
            if erosion_class: s["erosion_classes"].add(erosion_class)
            s["suitable_cash_crops"].update(combined_cash)
            s["suitable_field_crops"].update(field_crops)
            s["suitable_fruits"].update(fruit_crops)
            s["suitable_perennials"].update(perennial_crops)

    aer_summary_json = {}
    for code, s in sorted(aer_summary.items()):
        aer_summary_json[code] = {
            "zone_code": s["zone_code"],
            "zone_name": s["zone_name"],
            "climatic_zone": s["climatic_zone"],
            "elevation_zone": s["elevation_zone"],
            "polygon_count": s["polygon_count"],
            "soil_types": sorted(list(s["soil_types"])),
            "dominant_soil": next(iter(s["soil_types"]), ""),
            "terrains": sorted(list(s["terrains"])),
            "dominant_terrain": next(iter(s["terrains"]), ""),
            "rainfall_expectancies": sorted(list(s["rainfall_expectancies"])),
            "dominant_rainfall": next(iter(s["rainfall_expectancies"]), ""),
            "erosion_classes": sorted(list(s["erosion_classes"])),
            "suitable_cash_crops": sorted(list(s["suitable_cash_crops"])),
            "suitable_field_crops": sorted(list(s["suitable_field_crops"])),
            "suitable_fruits": sorted(list(s["suitable_fruits"])),
            "suitable_perennials": sorted(list(s["suitable_perennials"])),
            "all_suitable_crops": sorted(list(
                s["suitable_cash_crops"] | s["suitable_field_crops"] | s["suitable_fruits"] | s["suitable_perennials"]
            ))
        }

    output_geojson = {
        "type": "FeatureCollection",
        "features": normalized_features
    }

    print("[3/4] Writing output files to spatial directories...")
    base_step1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_dirs = [
        os.path.join(base_step1, "spatial")
    ]
    
    for d in target_dirs:
        os.makedirs(d, exist_ok=True)
        geojson_path = os.path.join(d, "nrmc_aer_boundaries.geojson")
        summary_path = os.path.join(d, "aer_summary.json")
        
        with open(geojson_path, "w", encoding="utf-8") as f:
            json.dump(output_geojson, f, ensure_ascii=False, indent=2)
            
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(aer_summary_json, f, ensure_ascii=False, indent=2)
            
        print(f"      Saved: {geojson_path} ({os.path.getsize(geojson_path):,} bytes)")
        print(f"      Saved: {summary_path} ({os.path.getsize(summary_path):,} bytes)")

    print(f"[4/4] Successfully preserved all {len(normalized_features)} polygons covering {len(aer_summary_json)} AER zones.")

if __name__ == "__main__":
    main()
