#!/usr/bin/env python3
"""
scrape_doa_cropsuitability.py
Concurrent scraper for Department of Agriculture Crop Suitability Portal (https://cropsuitability.doa.gov.lk/).
Enumerates all 25 administrative districts, extracts all 965 Agriculture Instructor (AI) Ranges,
and concurrently fetches Grama Niladhari Division (GND) soil, terrain, and rainfall mappings.

Outputs:
1. data/administrative/srilanka_gnd_soil_aer_mapping.csv
2. Data/Phase 1/Step 1/administrative/srilanka_gnd_soil_aer_mapping.csv
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
import re
import csv
import time
import random
import urllib3
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

urllib3.disable_warnings()

BASE_URL = "https://cropsuitability.doa.gov.lk"

def clean_cell(text):
    if not text:
        return ""
    # Strip HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Replace non-breaking space, tabs, newlines
    text = text.replace('&nbsp;', ' ').replace('\xa0', ' ').replace('\r', ' ').replace('\n', ' ').replace('\t', ' ')
    # Normalize multiple spaces
    return re.sub(r'\s+', ' ', text).strip()

def get_districts():
    print("[1/4] Enumerating all 25 administrative districts from map.html...")
    resp = requests.get(f"{BASE_URL}/map.html", verify=False, timeout=15)
    resp.raise_for_status()
    links = re.findall(r'href=[\'"]([^\'"]+\.php)[\'"]', resp.text, re.IGNORECASE)
    districts = sorted(list(set(links)))
    print(f"      Found {len(districts)} district pages: {', '.join(districts[:5])}...")
    return districts

def extract_ai_ranges_for_district(dist_file):
    dist_name = dist_file.replace(".php", "")
    url = f"{BASE_URL}/{dist_file}"
    try:
        resp = requests.get(url, verify=False, timeout=15)
        text = resp.text
        m1 = re.findall(r'openAction\(["\']([^"\']+)["\']\)', text)
        m2 = re.findall(r'user_name\s*=\s*["\']([^"\']+)["\']', text)
        m3 = re.findall(r'setCookie\(["\']([^"\']+)["\']\)', text)
        
        all_raw = m1 + m2 + m3
        cleaned_ranges = set()
        for item in all_raw:
            item_clean = item.strip()
            if len(item_clean) > 1 and not item_clean.startswith('$') and item_clean.lower() not in ['name', 'user_name']:
                cleaned_ranges.add(item_clean)
        return dist_name, sorted(list(cleaned_ranges))
    except Exception as e:
        print(f"      Error fetching district {dist_file}: {e}")
        return dist_name, []

def fetch_ai_range_data(dist_name, ai_range_name, max_retries=3):
    url = f"{BASE_URL}/action.php"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AgriTech/1.0"
    }
    cookies = {"name": ai_range_name}
    
    for attempt in range(max_retries):
        try:
            # Subtle jitter
            time.sleep(random.uniform(0.05, 0.15))
            resp = requests.get(url, headers=headers, cookies=cookies, verify=False, timeout=15)
            if resp.status_code == 200:
                trs = re.findall(r'<tr.*?>.*?</tr>', resp.text, re.DOTALL | re.IGNORECASE)
                rows = []
                for tr in trs:
                    raw_cells = re.findall(r'<t[dh].*?>.*?</t[dh]>', tr, re.DOTALL | re.IGNORECASE)
                    if len(raw_cells) >= 6:
                        cells = [clean_cell(c) for c in raw_cells[:6]]
                        # Skip header and description footer
                        if cells[0] in ['P_AI', 'P_AI >>>> Provincial Agriculture Instruction Division'] or cells[0].startswith('P_AI'):
                            continue
                        if 'Grama Niladari Division' in cells[1] or 'Agro Ecological Region' in cells[2]:
                            continue
                        if not any(cells):
                            continue
                        
                        # [P_AI, GND, AGRO_ECO_R, TERRAIN, MAJOR_SOIL, Annual_RF_mm]
                        p_ai = cells[0] or ai_range_name
                        gnd = cells[1]
                        aer = cells[2]
                        terrain = cells[3]
                        soil = cells[4]
                        rainfall = cells[5]
                        
                        if gnd or aer:
                            rows.append({
                                "district": dist_name,
                                "ai_range": p_ai,
                                "gnd_name": gnd,
                                "aer_code": aer,
                                "terrain": terrain,
                                "major_soil": soil,
                                "annual_rf_mm": rainfall
                            })
                return dist_name, ai_range_name, rows
        except Exception as e:
            if attempt == max_retries - 1:
                return dist_name, ai_range_name, []
            time.sleep(0.3 * (attempt + 1))
    return dist_name, ai_range_name, []

def main():
    start_time = time.time()
    districts = get_districts()
    
    print("[2/4] Scanning all districts to compile master AI Range list...")
    district_ai_map = {}
    total_ai_tasks = []
    
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures = {ex.submit(extract_ai_ranges_for_district, d): d for d in districts}
        for fut in as_completed(futures):
            dist_name, ai_ranges = fut.result()
            district_ai_map[dist_name] = ai_ranges
            for ai in ai_ranges:
                total_ai_tasks.append((dist_name, ai))
                
    print(f"      Total AI ranges identified across Sri Lanka: {len(total_ai_tasks)}")
    
    print(f"[3/4] Concurrently scraping GND data for {len(total_ai_tasks)} AI ranges using 8 workers...")
    all_gnd_records = []
    completed_count = 0
    empty_count = 0
    
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(fetch_ai_range_data, dist, ai) for dist, ai in total_ai_tasks]
        for fut in as_completed(futures):
            dist, ai, records = fut.result()
            completed_count += 1
            if records:
                all_gnd_records.extend(records)
            else:
                empty_count += 1
                
            if completed_count % 100 == 0 or completed_count == len(total_ai_tasks):
                print(f"      Progress: {completed_count}/{len(total_ai_tasks)} AI ranges queried | Total GND records collected: {len(all_gnd_records):,}")

    print(f"[4/4] Writing extracted GND records ({len(all_gnd_records):,}) to CSV...")
    
    base_step1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_dirs = [
        os.path.join(base_step1, "administrative")
    ]
    
    fieldnames = ["district", "ai_range", "gnd_name", "aer_code", "terrain", "major_soil", "annual_rf_mm"]
    
    for d in target_dirs:
        os.makedirs(d, exist_ok=True)
        csv_path = os.path.join(d, "srilanka_gnd_soil_aer_mapping.csv")
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in all_gnd_records:
                writer.writerow(r)
        print(f"      Saved: {csv_path} ({os.path.getsize(csv_path):,} bytes, {len(all_gnd_records):,} rows)")

    total_time = time.time() - start_time
    print(f"\nCompleted in {total_time:.1f}s. Extracted {len(all_gnd_records):,} GND division records.")

if __name__ == "__main__":
    main()
