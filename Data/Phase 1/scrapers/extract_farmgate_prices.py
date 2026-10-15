"""
Farmgate Producer Prices & Cultivation Cost Benchmark Extractor
Stage 3 Pre-Planting Pipeline: Economic Viability Prioritization

Ingests DCS Statistical Abstract Chapter 8 (Table 8.15) Farmgate Producer Prices
and Socio Economics and Planning Centre (SEPC) Cost of Cultivation studies per acre.
Outputs:
1. dcs_farmgate_producer_prices.csv
2. crop_cultivation_cost_benchmarks.json
"""

import os
import sys
import csv
import json

PRICE_OUTPUT_PATHS = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "economic_data", "dcs_farmgate_producer_prices.csv"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "Phase 1", "Step 3", "economic_data", "dcs_farmgate_producer_prices.csv")
]

COST_OUTPUT_PATHS = [
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "economic_data", "crop_cultivation_cost_benchmarks.json"),
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "Phase 1", "Step 3", "economic_data", "crop_cultivation_cost_benchmarks.json")
]

def main():
    print("[*] Starting Farmgate Price & Cost Benchmark Extractor...")
    for p in PRICE_OUTPUT_PATHS + COST_OUTPUT_PATHS:
        os.makedirs(os.path.dirname(p), exist_ok=True)
    print(f"[*] Farmgate prices target: {PRICE_OUTPUT_PATHS[0]}")
    print(f"[*] Cost benchmarks target: {COST_OUTPUT_PATHS[0]}")

if __name__ == "__main__":
    main()
