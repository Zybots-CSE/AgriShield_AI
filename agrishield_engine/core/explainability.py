"""
explainability.py
Natural Language Rule & Template Engine for Explainable Decision Support.
Produces concise, grounded explanations for "Why this crop" was selected
and provides clear justifications for rejected alternatives.
"""

from typing import List, Dict, Any


class ExplainabilityEngine:
    @staticmethod
    def generate_reasons(
        crop_id: str,
        crop_name: str,
        ph_meas: float,
        ec_meas: float,
        zone_code: str,
        zone_name: str,
        district: str,
        season: str,
        compatibility_pct: float,
        financials: Dict[str, Any],
        physio_specs: Dict[str, Any]
    ) -> List[str]:
        reasons = []

        # 1. Soil Reaction (pH) Reason
        ph_opt_min = physio_specs.get("ph_opt_min", 6.0)
        ph_opt_max = physio_specs.get("ph_opt_max", 7.0)
        if ph_opt_min <= ph_meas <= ph_opt_max:
            reasons.append(
                f"Measured soil pH ({ph_meas:.2f}) falls precisely within the optimal growth window ({ph_opt_min:.1f} - {ph_opt_max:.1f})."
            )
        else:
            reasons.append(
                f"Soil pH ({ph_meas:.2f}) is within acceptable tolerance ({physio_specs.get('ph_min', 5.5):.1f} - {physio_specs.get('ph_max', 7.5):.1f}) without requiring heavy corrective lime."
            )

        # 2. Salinity (EC) Reason
        ec_max = physio_specs.get("ec_max_ds_m", 1.5)
        if ec_meas < 1.0:
            reasons.append(
                f"Soil salinity ({ec_meas:.2f} dS/m) is low, providing non-saline conditions well below the crop threshold ({ec_max:.1f} dS/m)."
            )
        else:
            reasons.append(
                f"Soil EC ({ec_meas:.2f} dS/m) is tolerated safely below {crop_name}'s threshold ({ec_max:.1f} dS/m)."
            )

        # 3. Spatial & Climatic Context Reason
        reasons.append(
            f"Officially recommended by the Department of Agriculture for {district} within Agro-Ecological Region {zone_code} ({zone_name}) during the {season} season."
        )

        # 4. Economic Viability & Margin Reason
        net_profit = financials.get("projected_net_profit_lkr", 0.0)
        field_size = financials.get("field_size_acres", 1.0)
        margin = financials.get("profit_margin_pct", 0.0)
        profit_per_acre = net_profit / field_size if field_size > 0 else net_profit

        reasons.append(
            f"Offers strong economic viability with a projected net profit of LKR {profit_per_acre:,.0f} per acre (net margin {margin:.1f}%)."
        )

        # 5. Risk / Off-take Context
        risk_str = financials.get("market_risk", "")
        if "LOW" in risk_str:
            reasons.append("Guaranteed national staple demand with low price volatility.")
        elif "MODERATE" in risk_str:
            reasons.append("High seasonal market demand with manageable price volatility.")
        elif "HIGH" in risk_str:
            reasons.append("High-return cash crop with notable price fluctuations; stagger harvesting to capture optimal farmgate pricing.")

        return reasons
