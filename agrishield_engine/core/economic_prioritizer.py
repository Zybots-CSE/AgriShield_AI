"""
economic_prioritizer.py
Economic Viability Prioritization, Historical Yields & Farmgate Price Modeling.
Computes expected gross revenue, net seasonal returns, profit margin %,
and stress-aware composite ranking index.
"""

import json
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple

from agrishield_engine.config import (
    PADDY_DISTRICT_YIELDS_CSV,
    HIGHLAND_CROPS_CSV,
    FARMGATE_PRICES_CSV,
    CROP_COST_BENCHMARKS_JSON,
)


class EconomicPrioritizer:
    def __init__(
        self,
        paddy_yields_path=PADDY_DISTRICT_YIELDS_CSV,
        highland_path=HIGHLAND_CROPS_CSV,
        prices_path=FARMGATE_PRICES_CSV,
        costs_path=CROP_COST_BENCHMARKS_JSON,
    ):
        self.paddy_yields_df = pd.read_csv(paddy_yields_path)
        self.prices_df = pd.read_csv(prices_path)
        self.prices = self.prices_df.set_index("crop_id").to_dict(orient="index")

        with open(costs_path, "r", encoding="utf-8") as f:
            costs_data = json.load(f)
            self.costs = {item["crop_id"]: item for item in costs_data}

    def get_price(self, crop_id: str, season: str = "YALA") -> Tuple[float, float]:
        """
        Returns (farmgate_price_per_kg, price_volatility_idx).
        """
        key = crop_id
        if key not in self.prices:
            for k in self.prices:
                if k in crop_id or crop_id in k:
                    key = k
                    break

        if key in self.prices:
            p_data = self.prices[key]
            vol = float(p_data.get("price_volatility_idx", 0.20))
            if season.upper() == "MAHA":
                price = float(p_data.get("maha_avg_price_lkr", p_data.get("annual_avg_price_lkr", 150.0)))
            else:
                price = float(p_data.get("yala_avg_price_lkr", p_data.get("annual_avg_price_lkr", 150.0)))
            return price, vol

        return 120.0, 0.20

    def get_expected_yield_per_acre(
        self,
        crop_id: str,
        district: str,
        season: str = "YALA",
        water_regime: str = "irrigated"
    ) -> float:
        """
        Retrieves 3-year rolling average yield per acre for crop in district.
        """
        # If paddy / rice
        if "rice" in crop_id or "paddy" in crop_id:
            df_dist = self.paddy_yields_df[
                (self.paddy_yields_df["district"].str.lower() == district.lower()) &
                (self.paddy_yields_df["season_type"].str.lower() == season.lower())
            ]
            if not df_dist.empty:
                if water_regime == "irrigated":
                    col = "yield_major_irrigation_kg_ha"
                else:
                    col = "yield_rainfed_kg_ha"
                mean_kg_ha = df_dist[col].dropna().tail(3).mean()
                if pd.notna(mean_kg_ha) and mean_kg_ha > 0:
                    return round(float(mean_kg_ha) / 2.471, 1)

            # Fallback for paddy
            return 2100.0 if water_regime == "irrigated" else 1500.0

        # Highland crops from cost benchmark yields
        key = crop_id
        if key not in self.costs:
            for k in self.costs:
                if k in crop_id or crop_id in k:
                    key = k
                    break

        if key in self.costs:
            bench_yields = self.costs[key].get("benchmark_yield_kg_per_acre", {})
            if "dry" in district.lower() or district in ["Anuradhapura", "Polonnaruwa", "Ampara", "Hambantota"]:
                return float(bench_yields.get("dry_zone_irrigated", 2500.0))
            elif district in ["Kandy", "Matale", "Kurunegala"]:
                return float(bench_yields.get("intermediate_zone", 2200.0))
            else:
                return float(bench_yields.get("wet_zone", 1800.0))

        return 2000.0

    def get_cultivation_cost_per_acre(self, crop_id: str) -> float:
        key = crop_id
        if key not in self.costs:
            for k in self.costs:
                if k in crop_id or crop_id in k:
                    key = k
                    break

        if key in self.costs:
            costs_dict = self.costs[key].get("cost_per_acre_lkr", {})
            return float(costs_dict.get("total_production_cost_per_acre", 250000.0))

        # Defaults by category
        if "rice" in crop_id or "paddy" in crop_id:
            return 120000.0
        return 280000.0

    def prioritize_crops(
        self,
        scored_crops: Dict[str, Dict[str, float]],
        district: str,
        season: str = "YALA",
        field_size_acres: float = 1.0,
        water_regime: str = "irrigated",
        ph: float = 6.5,
        ec: float = 0.8
    ) -> List[Dict[str, Any]]:
        """
        Combines agronomic scores with economic returns using dynamic alpha weighting.
        """
        # Dynamic alpha calculation:
        # Default alpha = 0.55. If marginal soil stress, increase to 0.80 to prioritize safety.
        if (5.0 <= ph < 5.5) or (1.5 <= ec < 2.0):
            alpha = 0.80
        else:
            alpha = 0.55

        crop_financials = {}
        net_profits = []

        for crop_id, score_info in scored_crops.items():
            yield_per_acre = self.get_expected_yield_per_acre(crop_id, district, season, water_regime)
            total_yield = yield_per_acre * field_size_acres
            price, vol = self.get_price(crop_id, season)
            gross_rev = total_yield * price
            cost_per_acre = self.get_cultivation_cost_per_acre(crop_id)
            total_cost = cost_per_acre * field_size_acres
            net_profit = gross_rev - total_cost
            margin_pct = (net_profit / gross_rev * 100.0) if gross_rev > 0 else 0.0

            net_profits.append(net_profit)

            # Risk categorization
            if vol > 0.30:
                risk_str = f"HIGH_PRICE_VOLATILITY (sigma = {vol:.2f})"
            elif vol > 0.15:
                risk_str = f"MODERATE_SEASONAL_VOLATILITY (sigma = {vol:.2f})"
            else:
                risk_str = f"LOW_PRICE_VOLATILITY (sigma = {vol:.2f})"

            crop_financials[crop_id] = {
                "yield_per_acre": yield_per_acre,
                "total_yield": total_yield,
                "price": price,
                "volatility": vol,
                "gross_rev": gross_rev,
                "total_cost": total_cost,
                "net_profit": net_profit,
                "margin_pct": margin_pct,
                "risk_str": risk_str,
                "score_agri": score_info["score_agri"],
                "compatibility_pct": score_info["compatibility_pct"]
            }

        # Min-Max Normalization of net profits
        min_p = min(net_profits) if net_profits else 0.0
        max_p = max(net_profits) if net_profits else 1.0
        denom = (max_p - min_p) if (max_p - min_p) > 0 else 1.0

        ranked_list = []
        for crop_id, fin in crop_financials.items():
            s_econ = max(0.0, min(1.0, (fin["net_profit"] - min_p) / denom))
            composite_index = (alpha * fin["score_agri"]) + ((1.0 - alpha) * s_econ)

            ranked_list.append({
                "crop_id": crop_id,
                "composite_rank_index": round(composite_index, 3),
                "agronomic_compatibility_pct": fin["compatibility_pct"],
                "economic_profitability_score": round(s_econ, 3),
                "financial_projections": {
                    "field_size_acres": field_size_acres,
                    "expected_yield_kg_per_acre": fin["yield_per_acre"],
                    "total_expected_yield_kg": round(fin["total_yield"], 1),
                    "farmgate_price_per_kg_lkr": fin["price"],
                    "expected_gross_revenue_lkr": round(fin["gross_rev"], 2),
                    "estimated_production_cost_lkr": round(fin["total_cost"], 2),
                    "projected_net_profit_lkr": round(fin["net_profit"], 2),
                    "profit_margin_pct": round(fin["margin_pct"], 2),
                    "market_risk": fin["risk_str"]
                }
            })

        # Sort descending by composite ranking index
        ranked_list.sort(key=lambda x: x["composite_rank_index"], reverse=True)
        return ranked_list
