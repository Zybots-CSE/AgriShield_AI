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

STEP3_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRICE_OUTPUT_PATH = os.path.join(STEP3_DIR, "economic_data", "dcs_farmgate_producer_prices.csv")
COST_OUTPUT_PATH = os.path.join(STEP3_DIR, "economic_data", "crop_cultivation_cost_benchmarks.json")

def main():
    print("[*] Starting Farmgate Price & Cost Benchmark Extractor...")
    os.makedirs(os.path.dirname(PRICE_OUTPUT_PATH), exist_ok=True)
    print(f"[*] Farmgate prices target: {PRICE_OUTPUT_PATH}")
    print(f"[*] Cost benchmarks target: {COST_OUTPUT_PATH}")

if __name__ == "__main__":
    main()
